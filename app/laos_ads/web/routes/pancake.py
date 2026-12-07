from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any, Optional
from laos_ads.pancake.client import PancakeClient
from laos_ads.pancake.analytics import PancakeAnalytics
from laos_ads.pancake.orders import PancakeOrderManager
from laos_ads.web.schemas import PancakeStatsResponse, PancakeSummaryResponse

router = APIRouter(prefix="/api/pancake", tags=["Pancake"])


@router.get("/stats", response_model=PancakeStatsResponse)
def get_pancake_stats():
    client = PancakeClient()
    analytics = PancakeAnalytics()
    orders_mgr = PancakeOrderManager()

    if not client.is_connected:
        return PancakeStatsResponse(
            is_connected=False,
            total_products=0,
            total_orders=0,
            delivered_orders=0,
            delivery_rate_pct=0.0,
            return_rate_pct=0.0,
            total_revenue_lak=0.0,
            top_historical_products=[],
            lifetime={},
            recent={}
        )

    try:
        summary = analytics.get_lifetime_summary()
        recent = analytics.get_recent_summary()
        top_prods = orders_mgr.get_top_delivered_products(limit=15)

        top_list = []
        for p in top_prods:
            top_list.append({
                "sku": p.get("product_code", ""),
                "name": p.get("product_name", ""),
                "total_orders": p.get("total_orders", 0),
                "delivered_orders": p.get("delivered_orders", 0),
                "delivery_rate_pct": p.get("delivery_rate_pct", 0.0),
                "return_rate_pct": p.get("return_rate_pct", 0.0),
                "revenue_lak": p.get("revenue_lak", 0.0)
            })

        return PancakeStatsResponse(
            is_connected=True,
            total_products=summary.get("total_products_in_warehouse", 0),
            total_orders=summary.get("total_orders", 0),
            delivered_orders=summary.get("delivered_orders", 0),
            delivery_rate_pct=summary.get("overall_delivery_rate_pct", 0.0),
            return_rate_pct=summary.get("overall_return_rate_pct", 0.0),
            total_revenue_lak=summary.get("total_revenue_lak", 0.0),
            top_historical_products=top_list,
            lifetime=summary,
            recent=recent
        )
    except Exception:
        return PancakeStatsResponse(
            is_connected=False,
            total_products=0,
            total_orders=0,
            delivered_orders=0,
            delivery_rate_pct=0.0,
            return_rate_pct=0.0,
            total_revenue_lak=0.0,
            top_historical_products=[],
            lifetime={},
            recent={}
        )


@router.get("/summary", response_model=PancakeSummaryResponse)
def get_pancake_summary():
    """
    Detailed separation of Lifetime Historical Metrics vs Period-Specific (7D, 30D, 90D, 180D) performance.
    """
    client = PancakeClient()
    analytics = PancakeAnalytics()

    if not client.is_connected:
        return PancakeSummaryResponse(
            is_connected=False,
            lifetime={},
            recent={}
        )

    lifetime = analytics.get_lifetime_summary()
    recent = analytics.get_recent_summary()

    return PancakeSummaryResponse(
        is_connected=True,
        lifetime=lifetime,
        recent=recent
    )


@router.get("/sku/{product_code}")
def get_pancake_sku_performance(product_code: str):
    """
    Get SKU-level Lifetime Historical (Target A) vs Recent Period metrics and trend.
    """
    analytics = PancakeAnalytics()
    data = analytics.get_sku_historical_and_recent_performance(product_code)
    if not data:
        raise HTTPException(status_code=404, detail=f"SKU {product_code} not found in Pancake database")
    return data
