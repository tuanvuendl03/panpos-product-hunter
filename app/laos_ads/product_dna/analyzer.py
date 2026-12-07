# -*- coding: utf-8 -*-
"""Pancake Dataset DNA Analyzer — Full statistical inspection & prediction calibration."""

import statistics
from typing import Dict, Any, List, Optional
from laos_ads.pancake.client import PancakeClient
from laos_ads.pancake.feedback import PancakeFeedbackLoop


class PancakeDNAAnalyzer:
    def __init__(self, client: Optional[PancakeClient] = None):
        self.client = client or PancakeClient()
        self.feedback_loop = PancakeFeedbackLoop(self.client)

    def analyze_full_dataset(self) -> Dict[str, Any]:
        """Perform comprehensive statistical analysis on all active products in Pancake DB."""
        if not self.client.is_connected:
            return {"error": "Pancake database not available"}

        with self.client.get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Fetch products with active sales
            rows = cursor.execute("""
            SELECT product_code, product_name, retail_price, total_orders, delivered_orders,
                   returned_orders, return_rate, total_sold_revenue
            FROM products
            WHERE total_orders >= 5
            """).fetchall()

            total_sample = len(rows)
            if total_sample == 0:
                return {"status": "No active products found"}

            delivery_rates = []
            return_rates = []
            revenues = []
            actual_scores = []
            gaps = []

            for r in rows:
                t_o = r["total_orders"]
                d_o = r["delivered_orders"]
                deliv_pct = (d_o / t_o * 100) if t_o > 0 else 0.0
                ret_pct = r["return_rate"] or 0.0
                
                delivery_rates.append(deliv_pct)
                return_rates.append(ret_pct)
                revenues.append(r["total_sold_revenue"] or 0.0)

                act_score = self.feedback_loop.calculate_actual_score(dict(r))
                actual_scores.append(act_score)

                # Estimated heuristic predicted score for calibration
                # Base heuristic = 8.5 for typical candidate
                simulated_predicted = 8.5
                gaps.append(act_score - simulated_predicted)

            mean_deliv = statistics.mean(delivery_rates) if delivery_rates else 0.0
            median_deliv = statistics.median(delivery_rates) if delivery_rates else 0.0
            mean_return = statistics.mean(return_rates) if return_rates else 0.0
            median_return = statistics.median(return_rates) if return_rates else 0.0

            mean_gap = statistics.mean(gaps) if gaps else 0.0
            median_gap = statistics.median(gaps) if gaps else 0.0

            # Determine bias
            bias = "Underestimation" if mean_gap > 0 else "Overestimation"

            return {
                "active_products_analyzed": total_sample,
                "delivery_rate": {
                    "mean_pct": round(mean_deliv, 1),
                    "median_pct": round(median_deliv, 1),
                },
                "return_rate": {
                    "mean_pct": round(mean_return, 1),
                    "median_pct": round(median_return, 1),
                },
                "calibration": {
                    "mean_prediction_gap": round(mean_gap, 2),
                    "median_prediction_gap": round(median_gap, 2),
                    "prediction_bias": bias,
                    "formula": "Prediction Gap = Actual Performance Score - Predicted Score"
                }
            }
