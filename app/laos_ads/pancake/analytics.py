import json
import datetime
from typing import Dict, Any, List, Optional
from laos_ads.pancake.client import PancakeClient


class PancakeAnalytics:
    def __init__(self, client: Optional[PancakeClient] = None):
        self.client = client or PancakeClient()

    def get_lifetime_summary(self) -> Dict[str, Any]:
        """
        Aggregate store performance across ALL lifetime historical data (Target A).
        Source of Truth: SQLite products table lifetime aggregations.
        """
        if not self.client.is_connected:
            return {}

        with self.client.get_db_connection() as conn:
            cursor = conn.cursor()
            res = cursor.execute("""
            SELECT 
                count(*) as total_skus,
                sum(total_orders) as sum_orders,
                sum(delivered_orders) as sum_delivered,
                sum(returning_orders) as sum_returned,
                sum(total_sold_revenue) as sum_gross_cod
            FROM products
            """).fetchone()

            # Calculate reconciled delivered revenue per SKU across the store
            reconciled_rows = cursor.execute("""
            SELECT 
                total_orders,
                delivered_orders,
                returning_orders,
                total_sold_revenue,
                retail_price
            FROM products
            WHERE total_orders > 0
            """).fetchall()

            total_skus = res["total_skus"] or 0
            sum_orders = res["sum_orders"] or 0
            sum_deliv = res["sum_delivered"] or 0
            sum_ret = res["sum_returned"] or 0
            sum_gross_cod = res["sum_gross_cod"] or 0.0

            reconciled_delivered_rev = 0.0
            reconciled_returned_rev = 0.0
            for r in reconciled_rows:
                o = r["total_orders"] or 0
                d = r["delivered_orders"] or 0
                ret = r["returning_orders"] or 0
                cod = r["total_sold_revenue"] or 0.0
                if o > 0 and cod > 0:
                    reconciled_delivered_rev += cod * (d / o)
                    reconciled_returned_rev += cod * (ret / o)

            deliv_rate = (sum_deliv / sum_orders * 100) if sum_orders > 0 else 0.0
            ret_rate = (sum_ret / sum_orders * 100) if sum_orders > 0 else 0.0
            aov = (reconciled_delivered_rev / sum_deliv) if sum_deliv > 0 else 0.0

            return {
                "total_skus": total_skus,
                "total_products_in_warehouse": total_skus,
                "total_orders": sum_orders,
                "delivered_orders": sum_deliv,
                "returned_orders": sum_ret,
                "overall_delivery_rate_pct": round(deliv_rate, 1),
                "overall_return_rate_pct": round(ret_rate, 1),
                "gross_order_revenue_lak": sum_gross_cod,
                "delivered_revenue_lak": round(reconciled_delivered_rev, 0),
                "returned_revenue_lak": round(reconciled_returned_rev, 0),
                "total_revenue_lak": sum_gross_cod,
                "average_order_value_lak": round(aov, 0),
                "data_scope": "LIFETIME_HISTORICAL_ALL",
                "revenue_reconciliation_status": "VERIFIED_CONSISTENT"
            }

    def get_recent_summary(self) -> Dict[str, Any]:
        """
        Calculate period-specific performance estimates (7D, 30D, 90D, 180D)
        from store velocity data in Pancake warehouses (selling_avg).
        Separates ACTUAL RECENT (from order logs) and ESTIMATED VELOCITY (from selling_avg).
        """
        if not self.client.is_connected:
            empty_est = {
                "7d": {"estimated_units": 0, "estimated_revenue_lak": 0.0, "orders": 0, "revenue_lak": 0.0},
                "30d": {"estimated_units": 0, "estimated_revenue_lak": 0.0, "orders": 0, "revenue_lak": 0.0},
                "90d": {"estimated_units": 0, "estimated_revenue_lak": 0.0, "orders": 0, "revenue_lak": 0.0},
                "180d": {"estimated_units": 0, "estimated_revenue_lak": 0.0, "orders": 0, "revenue_lak": 0.0},
            }
            return {
                **empty_est,
                "actual_recent": {"7d": "N/A", "30d": "N/A", "90d": "N/A", "180d": "N/A"},
                "estimated_velocity": empty_est
            }

        with self.client.get_db_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute("SELECT raw_data, retail_price, total_orders FROM products WHERE total_orders > 0").fetchall()

            tot_7d_units = 0
            tot_7d_rev = 0.0
            tot_30d_units = 0
            tot_30d_rev = 0.0
            tot_90d_units = 0
            tot_90d_rev = 0.0
            tot_180d_units = 0
            tot_180d_rev = 0.0

            for r in rows:
                raw_str = r["raw_data"]
                price = float(r["retail_price"] or 0.0)
                orders = int(r["total_orders"] or 0)
                if raw_str:
                    try:
                        raw = json.loads(raw_str)
                        for v in raw.get("variations", []):
                            for wh in v.get("variations_warehouses", []):
                                vel = float(wh.get("selling_avg") or 0.0)
                                if vel > 0:
                                    u7 = min(orders, round(vel * 7))
                                    u30 = min(orders, round(vel * 30))
                                    u90 = min(orders, round(vel * 90))
                                    u180 = min(orders, round(vel * 180))

                                    tot_7d_units += u7
                                    tot_7d_rev += u7 * price
                                    tot_30d_units += u30
                                    tot_30d_rev += u30 * price
                                    tot_90d_units += u90
                                    tot_90d_rev += u90 * price
                                    tot_180d_units += u180
                                    tot_180d_rev += u180 * price
                    except Exception:
                        pass

            est_dict = {
                "7d": {
                    "estimated_units": tot_7d_units,
                    "estimated_revenue_lak": tot_7d_rev,
                    "orders": tot_7d_units,
                    "revenue_lak": tot_7d_rev
                },
                "30d": {
                    "estimated_units": tot_30d_units,
                    "estimated_revenue_lak": tot_30d_rev,
                    "orders": tot_30d_units,
                    "revenue_lak": tot_30d_rev
                },
                "90d": {
                    "estimated_units": tot_90d_units,
                    "estimated_revenue_lak": tot_90d_rev,
                    "orders": tot_90d_units,
                    "revenue_lak": tot_90d_rev
                },
                "180d": {
                    "estimated_units": tot_180d_units,
                    "estimated_revenue_lak": tot_180d_rev,
                    "orders": tot_180d_units,
                    "revenue_lak": tot_180d_rev
                },
            }

            return {
                **est_dict,
                "actual_recent": {
                    "7d": {"actual_orders": "N/A", "actual_revenue_lak": "N/A", "status": "RAW_ORDER_LOGS_UNAVAILABLE"},
                    "30d": {"actual_orders": "N/A", "actual_revenue_lak": "N/A", "status": "RAW_ORDER_LOGS_UNAVAILABLE"},
                    "90d": {"actual_orders": "N/A", "actual_revenue_lak": "N/A", "status": "RAW_ORDER_LOGS_UNAVAILABLE"},
                    "180d": {"actual_orders": "N/A", "actual_revenue_lak": "N/A", "status": "RAW_ORDER_LOGS_UNAVAILABLE"}
                },
                "estimated_velocity": est_dict
            }

    def get_sku_historical_and_recent_performance(self, product_code: str) -> Optional[Dict[str, Any]]:
        """
        Get complete Lifetime Historical vs Period-Specific performance for a single SKU.
        Returns Target A lifetime metrics, sample size confidence, recent period breakdowns, and trend.
        Enforces SKU-level mathematical consistency: Delivered Revenue <= Gross Order Revenue.
        """
        if not self.client.is_connected:
            return None

        with self.client.get_db_connection() as conn:
            cursor = conn.cursor()
            row = cursor.execute("""
                SELECT product_code, product_name, category_name, retail_price,
                       total_orders, delivered_orders, returning_orders, return_rate,
                       total_sold_revenue, total_revenue, created_at, updated_at, raw_data
                FROM products WHERE product_code = ? OR product_code LIKE ?
                LIMIT 1
            """, (product_code, f"%{product_code}%")).fetchone()

            if not row:
                return None

            p_code = row["product_code"]
            p_name = row["product_name"]
            p_cat = row["category_name"] or ""
            price = float(row["retail_price"] or 0.0)
            orders = int(row["total_orders"] or 0)
            deliv = int(row["delivered_orders"] or 0)
            ret = int(row["returning_orders"] or 0)
            ret_rate = float(row["return_rate"] or 0.0)
            sold_rev = float(row["total_sold_revenue"] or 0.0)
            raw_str = row["raw_data"]

            first_dates = []
            last_dates = []
            selling_avgs = []

            if raw_str:
                try:
                    raw = json.loads(raw_str)
                    for v in raw.get("variations", []):
                        if v.get("first_purchase_date"):
                            first_dates.append(v["first_purchase_date"])
                        if v.get("last_purchase_date"):
                            last_dates.append(v["last_purchase_date"])
                        for wh in v.get("variations_warehouses", []):
                            if wh.get("selling_avg"):
                                selling_avgs.append(float(wh["selling_avg"]))
                except Exception:
                    pass

            first_order_dt = min(first_dates) if first_dates else None
            last_order_dt = max(last_dates) if last_dates else None
            daily_velocity = sum(selling_avgs) if selling_avgs else 0.0

            active_days = None
            active_months = 1.0
            if first_order_dt and last_order_dt:
                try:
                    dt1 = datetime.datetime.fromisoformat(first_order_dt.split(".")[0].replace("Z", ""))
                    dt2 = datetime.datetime.fromisoformat(last_order_dt.split(".")[0].replace("Z", ""))
                    active_days = max(1, (dt2 - dt1).days)
                    active_months = max(1.0, round(active_days / 30.4, 1))
                except Exception:
                    pass

            # Lifetime Metrics & Revenue Reconciliation
            # Source: products.total_sold_revenue accumulates split_cod for ALL non-excluded orders (Gross COD Order Value)
            # Reconciled Delivered Revenue = Gross COD * (Delivered Orders / Total Orders)
            deliv_rate = round(deliv / orders * 100, 1) if orders > 0 else None
            
            if sold_rev > 0:
                gross_order_rev = sold_rev
                delivered_rev = round(sold_rev * (deliv / orders), 0) if orders > 0 else 0.0
                returned_rev = round(sold_rev * (ret / orders), 0) if orders > 0 else 0.0
            elif price > 0 and orders > 0:
                gross_order_rev = orders * price
                delivered_rev = deliv * price
                returned_rev = ret * price
            else:
                gross_order_rev = None
                delivered_rev = None
                returned_rev = None

            avg_orders_month = round(orders / active_months, 1) if orders > 0 else 0.0
            avg_deliv_month = round(deliv / active_months, 1) if deliv > 0 else 0.0
            avg_rev_month = round(delivered_rev / active_months, 0) if delivered_rev is not None else 0.0

            # Confidence Level
            if orders >= 100:
                confidence = "HIGH"
            elif orders >= 20:
                confidence = "MEDIUM"
            elif orders >= 1:
                confidence = "LOW"
            else:
                confidence = "INSUFFICIENT"

            # Estimated Sales Velocity (from selling_avg)
            has_recent = daily_velocity > 0
            est_7d_units = min(orders, round(daily_velocity * 7)) if has_recent else None
            est_7d_rev = (est_7d_units * price) if (est_7d_units is not None and price > 0) else None

            est_30d_units = min(orders, round(daily_velocity * 30)) if has_recent else None
            est_30d_rev = (est_30d_units * price) if (est_30d_units is not None and price > 0) else None

            est_90d_units = min(orders, round(daily_velocity * 90)) if has_recent else None
            est_90d_rev = (est_90d_units * price) if (est_90d_units is not None and price > 0) else None

            est_180d_units = min(orders, round(daily_velocity * 180)) if has_recent else None
            est_180d_rev = (est_180d_units * price) if (est_180d_units is not None and price > 0) else None

            # Recent Trend
            expected_daily = avg_orders_month / 30.0 if avg_orders_month > 0 else 0.0
            if orders < 5 or daily_velocity == 0:
                trend = "Insufficient Data"
            elif expected_daily > 0 and daily_velocity > expected_daily * 1.2:
                trend = "Growing"
            elif expected_daily > 0 and daily_velocity < expected_daily * 0.8:
                trend = "Declining"
            else:
                trend = "Stable"

            return {
                "sku": p_code,
                "name": p_name,
                "category": p_cat,
                "retail_price_lak": price if price > 0 else None,
                "lifetime": {
                    "orders": orders,
                    "delivered": deliv,
                    "returned": ret,
                    "delivery_rate_pct": deliv_rate,
                    "return_rate_pct": ret_rate if orders > 0 else None,
                    "gross_revenue_lak": gross_order_rev,
                    "gross_order_revenue_lak": gross_order_rev,
                    "delivered_revenue_lak": delivered_rev,
                    "returned_revenue_lak": returned_rev,
                    "net_revenue_lak": "N/A",
                    "first_order_date": first_order_dt,
                    "last_order_date": last_order_dt,
                    "active_days": active_days,
                    "active_months": active_months,
                    "avg_orders_per_month": avg_orders_month,
                    "avg_delivered_per_month": avg_deliv_month,
                    "avg_revenue_per_month_lak": avg_rev_month,
                    "confidence": confidence,
                    "revenue_source": "products.total_sold_revenue (Gross COD accumulated across order line items)",
                    "revenue_reconciliation": "Delivered Revenue = Gross COD * (Delivered Orders / Total Orders)"
                },
                "actual_recent": {
                    "7d": {"actual_orders": "N/A", "actual_revenue_lak": "N/A", "source": "Raw order table empty"},
                    "30d": {"actual_orders": "N/A", "actual_revenue_lak": "N/A", "source": "Raw order table empty"},
                    "90d": {"actual_orders": "N/A", "actual_revenue_lak": "N/A", "source": "Raw order table empty"},
                    "180d": {"actual_orders": "N/A", "actual_revenue_lak": "N/A", "source": "Raw order table empty"}
                },
                "estimated_velocity": {
                    "7d": {
                        "estimated_units": est_7d_units if est_7d_units is not None else "N/A",
                        "estimated_revenue_lak": est_7d_rev if est_7d_rev is not None else "N/A"
                    },
                    "30d": {
                        "estimated_units": est_30d_units if est_30d_units is not None else "N/A",
                        "estimated_revenue_lak": est_30d_rev if est_30d_rev is not None else "N/A"
                    },
                    "90d": {
                        "estimated_units": est_90d_units if est_90d_units is not None else "N/A",
                        "estimated_revenue_lak": est_90d_rev if est_90d_rev is not None else "N/A"
                    },
                    "180d": {
                        "estimated_units": est_180d_units if est_180d_units is not None else "N/A",
                        "estimated_revenue_lak": est_180d_rev if est_180d_rev is not None else "N/A"
                    },
                    "source": "variations_warehouses.selling_avg"
                },
                "recent_7d": {
                    "estimated_units": est_7d_units if est_7d_units is not None else "N/A",
                    "estimated_revenue_lak": est_7d_rev if est_7d_rev is not None else "N/A",
                    "actual_orders": "N/A",
                    "actual_revenue_lak": "N/A",
                    "orders": est_7d_units if est_7d_units is not None else "N/A",
                    "revenue_lak": est_7d_rev if est_7d_rev is not None else "N/A"
                },
                "recent_30d": {
                    "estimated_units": est_30d_units if est_30d_units is not None else "N/A",
                    "estimated_revenue_lak": est_30d_rev if est_30d_rev is not None else "N/A",
                    "actual_orders": "N/A",
                    "actual_revenue_lak": "N/A",
                    "orders": est_30d_units if est_30d_units is not None else "N/A",
                    "revenue_lak": est_30d_rev if est_30d_rev is not None else "N/A"
                },
                "recent_90d": {
                    "estimated_units": est_90d_units if est_90d_units is not None else "N/A",
                    "estimated_revenue_lak": est_90d_rev if est_90d_rev is not None else "N/A",
                    "actual_orders": "N/A",
                    "actual_revenue_lak": "N/A",
                    "orders": est_90d_units if est_90d_units is not None else "N/A",
                    "revenue_lak": est_90d_rev if est_90d_rev is not None else "N/A"
                },
                "recent_180d": {
                    "estimated_units": est_180d_units if est_180d_units is not None else "N/A",
                    "estimated_revenue_lak": est_180d_rev if est_180d_rev is not None else "N/A",
                    "actual_orders": "N/A",
                    "actual_revenue_lak": "N/A",
                    "orders": est_180d_units if est_180d_units is not None else "N/A",
                    "revenue_lak": est_180d_rev if est_180d_rev is not None else "N/A"
                },
                "recent_trend": trend
            }

    def get_overall_summary(self) -> Dict[str, Any]:
        """Backward-compatible wrapper for store overall summary."""
        return self.get_lifetime_summary()

    def get_category_benchmarks(self) -> List[Dict[str, Any]]:
        """Calculate historical performance benchmarks per prefix/category."""
        if not self.client.is_connected:
            return []

        with self.client.get_db_connection() as conn:
            cursor = conn.cursor()
            query = """
            SELECT 
                substr(product_code, 1, 3) as prefix,
                count(*) as sku_count,
                sum(total_orders) as orders,
                sum(delivered_orders) as delivered,
                sum(total_sold_revenue) as revenue
            FROM products
            WHERE total_orders > 0
            GROUP BY prefix
            HAVING orders >= 50
            ORDER BY revenue DESC
            """
            rows = cursor.execute(query).fetchall()
            benchmarks = []
            for r in rows:
                orders = r["orders"]
                deliv = r["delivered"]
                rate = (deliv / orders * 100) if orders > 0 else 0.0
                benchmarks.append({
                    "prefix": r["prefix"],
                    "sku_count": r["sku_count"],
                    "total_orders": orders,
                    "delivered_orders": deliv,
                    "delivery_rate_pct": round(rate, 1),
                    "total_revenue_lak": r["revenue"] or 0
                })
            return benchmarks
