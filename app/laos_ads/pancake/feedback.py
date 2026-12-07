# -*- coding: utf-8 -*-
"""Feedback loop & calibration engine — comparing AI predictions with Pancake actual performance."""

import re
from typing import List, Dict, Any, Optional
from laos_ads.models import Product
from laos_ads.pancake.client import PancakeClient


class PancakeFeedbackLoop:
    def __init__(self, client: Optional[PancakeClient] = None):
        self.client = client or PancakeClient()

    def find_pancake_match(self, product_name: str, product_code: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Find matching product in Pancake database using multi-stage matching."""
        if not self.client.is_connected:
            return None

        with self.client.get_db_connection() as conn:
            cursor = conn.cursor()

            # 1. Exact Product Code match
            if product_code:
                row = cursor.execute("SELECT * FROM products WHERE product_code = ?", (product_code,)).fetchone()
                if row:
                    return dict(row)

            # 2. Keyword / Alias Search in product_name
            # Extract main keywords (e.g., 'ong tay', 'kinh', 'quan xip', 'mang boc', 'chong nang')
            cleaned_name = re.sub(r"[^\w\s]", "", product_name.lower())
            tokens = [t for t in cleaned_name.split() if len(t) > 2]
            
            for token in tokens[:3]:
                rows = cursor.execute("SELECT * FROM products WHERE product_name LIKE ? AND total_orders > 0 ORDER BY total_orders DESC LIMIT 3", (f"%{token}%",)).fetchall()
                if rows:
                    return dict(rows[0])

            return None

    def calculate_actual_score(self, pancake_data: Dict[str, Any]) -> float:
        """
        Calculate actual performance score (0 - 10 scale) from real Pancake data:
        - Delivery Rate: 40% (>=80% -> 10, 70% -> 8, 50% -> 5, <30% -> 2)
        - Return Rate Inverted: 30% (<=5% -> 10, <=10% -> 8, <=20% -> 5, >30% -> 1)
        - Sales Volume & Revenue: 30%
        """
        total_o = pancake_data.get("total_orders", 0)
        deliv_o = pancake_data.get("delivered_orders", 0)
        ret_rate = pancake_data.get("return_rate", 0.0) or 0.0
        revenue = pancake_data.get("total_sold_revenue", 0.0) or 0.0

        if total_o == 0:
            return 5.0 # Neutral if no history

        deliv_rate_pct = (deliv_o / total_o * 100) if total_o > 0 else 0.0

        # Delivery score (0 - 10)
        if deliv_rate_pct >= 80:
            deliv_score = 10.0
        elif deliv_rate_pct >= 65:
            deliv_score = 8.0 + (deliv_rate_pct - 65) / 15 * 2.0
        elif deliv_rate_pct >= 45:
            deliv_score = 5.5 + (deliv_rate_pct - 45) / 20 * 2.5
        else:
            deliv_score = max(1.0, deliv_rate_pct / 10.0)

        # Return score (0 - 10, lower return is better)
        if ret_rate <= 5.0:
            ret_score = 10.0
        elif ret_rate <= 10.0:
            ret_score = 8.5
        elif ret_rate <= 20.0:
            ret_score = 6.0
        elif ret_rate <= 30.0:
            ret_score = 3.5
        else:
            ret_score = 1.0

        # Revenue/Volume score (0 - 10)
        if revenue >= 50000000: # >= 50M LAK
            vol_score = 10.0
        elif revenue >= 15000000: # >= 15M LAK
            vol_score = 8.0
        elif revenue >= 5000000: # >= 5M LAK
            vol_score = 6.5
        else:
            vol_score = 5.0

        actual_score = round(0.40 * deliv_score + 0.30 * ret_score + 0.30 * vol_score, 2)
        return min(10.0, max(0.0, actual_score))

    def evaluate_product_with_feedback(self, product: Product) -> Dict[str, Any]:
        """Compare predicted score vs actual Pancake history and compute prediction gap."""
        match = self.find_pancake_match(product.name)
        if not match:
            return {
                "product_name": product.name,
                "matched_pancake_sku": None,
                "predicted_score": product.scores.overall_score,
                "actual_score": None,
                "prediction_gap": None,
                "status": "No historical Pancake record found (New Candidate)",
                "pancake_metrics": None
            }

        actual_score = self.calculate_actual_score(match)
        gap = round(actual_score - product.scores.overall_score, 2)

        return {
            "product_name": product.name,
            "matched_pancake_sku": match.get("product_code"),
            "matched_pancake_name": match.get("product_name"),
            "predicted_score": product.scores.overall_score,
            "actual_score": actual_score,
            "prediction_gap": gap,
            "status": "Verified with historical Pancake data",
            "pancake_metrics": {
                "total_orders": match.get("total_orders", 0),
                "delivered_orders": match.get("delivered_orders", 0),
                "return_rate_pct": round(match.get("return_rate", 0.0) or 0.0, 1),
                "revenue_lak": match.get("total_sold_revenue", 0.0)
            }
        }
