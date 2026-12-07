# -*- coding: utf-8 -*-
"""Pancake Order & Product Performance queries."""

from typing import List, Dict, Any, Optional
from laos_ads.pancake.client import PancakeClient


class PancakeOrderManager:
    def __init__(self, client: Optional[PancakeClient] = None):
        self.client = client or PancakeClient()

    def get_top_delivered_products(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Top products by delivered orders."""
        if not self.client.is_connected:
            return []

        query = """
        SELECT product_code, product_name, category_name, retail_price,
               total_orders, delivered_orders, returned_orders, return_rate, total_sold_revenue
        FROM products
        WHERE delivered_orders > 0
        ORDER BY delivered_orders DESC
        LIMIT ?
        """
        with self.client.get_db_connection() as conn:
            rows = conn.cursor().execute(query, (limit,)).fetchall()
            results = []
            for r in rows:
                total_o = r["total_orders"]
                deliv_o = r["delivered_orders"]
                deliv_rate = (deliv_o / total_o * 100) if total_o > 0 else 0.0
                results.append({
                    "product_code": r["product_code"],
                    "product_name": r["product_name"],
                    "category": r["category_name"],
                    "retail_price_lak": r["retail_price"] or 0,
                    "total_orders": total_o,
                    "delivered_orders": deliv_o,
                    "returned_orders": r["returned_orders"] or 0,
                    "delivery_rate_pct": round(deliv_rate, 1),
                    "return_rate_pct": round(r["return_rate"] or 0.0, 1),
                    "revenue_lak": r["total_sold_revenue"] or 0
                })
            return results

    def get_top_delivery_rate_products(self, min_orders: int = 20, limit: int = 20) -> List[Dict[str, Any]]:
        """Top products by delivery success rate (filtering for statistical significance)."""
        if not self.client.is_connected:
            return []

        query = """
        SELECT product_code, product_name, category_name, retail_price,
               total_orders, delivered_orders, returned_orders, return_rate, total_sold_revenue
        FROM products
        WHERE total_orders >= ? AND delivered_orders > 0
        ORDER BY (CAST(delivered_orders AS REAL) / total_orders) DESC, delivered_orders DESC
        LIMIT ?
        """
        with self.client.get_db_connection() as conn:
            rows = conn.cursor().execute(query, (min_orders, limit)).fetchall()
            results = []
            for r in rows:
                total_o = r["total_orders"]
                deliv_o = r["delivered_orders"]
                deliv_rate = (deliv_o / total_o * 100) if total_o > 0 else 0.0
                results.append({
                    "product_code": r["product_code"],
                    "product_name": r["product_name"],
                    "category": r["category_name"],
                    "retail_price_lak": r["retail_price"] or 0,
                    "total_orders": total_o,
                    "delivered_orders": deliv_o,
                    "returned_orders": r["returned_orders"] or 0,
                    "delivery_rate_pct": round(deliv_rate, 1),
                    "return_rate_pct": round(r["return_rate"] or 0.0, 1),
                    "revenue_lak": r["total_sold_revenue"] or 0
                })
            return results
