# -*- coding: utf-8 -*-
"""Pydantic Schemas for Laos Ads Intelligence Web API."""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class KPICard(BaseModel):
    label: str
    value: str
    subtext: Optional[str] = None
    badge: Optional[str] = None


class ModelStatus(BaseModel):
    model_name: str = "Product DNA Intelligence"
    version: str = "3.0"
    verdict: str = "B — Promising but insufficient evidence"
    controlled_meta_ads_evidence: str = "NOT AVAILABLE"
    sample_size_orders: int = 26494
    warehouse_skus: int = 38375
    temporal_robustness_score: float = 88.5
    status_badge: str = "PROMISING"


class DashboardResponse(BaseModel):
    kpis: Dict[str, Any]
    model_status: ModelStatus
    top_hunter_preview: List[Dict[str, Any]]
    pancake_connected: bool
    last_sync: str


class ProductSummary(BaseModel):
    id: int
    name: str
    name_lao: Optional[str] = None
    name_thai: Optional[str] = None
    name_chinese: Optional[str] = None
    sku: Optional[str] = None
    category: str
    price_lak: float
    supplier_price_cny: Optional[float] = None
    weight_grams: Optional[float] = None
    overall_score: float
    dna_score: float
    dna_match_pct: float
    pattern_match_pct: float
    product_similarity_pct: float
    winner_similarity_pct: float
    novelty_score: float
    novelty_type: str = "Derived Metric"
    competition_level: str
    advertiser_count: Optional[int] = None
    ad_count: Optional[int] = None
    risk_level: str
    risk_confidence: str
    action: str
    recent_trend: Optional[str] = "Insufficient Data"
    why_recommended: List[str] = []
    warnings: List[str] = []


class ProductListResponse(BaseModel):
    items: List[ProductSummary]
    total: int
    page: int
    page_size: int
    total_pages: int
    categories: List[str]


class LifetimeMetrics(BaseModel):
    orders: int = 0
    delivered: int = 0
    returned: int = 0
    delivery_rate_pct: Optional[float] = None
    return_rate_pct: Optional[float] = None
    gross_revenue_lak: Optional[float] = None
    gross_order_revenue_lak: Optional[float] = None
    delivered_revenue_lak: Optional[float] = None
    returned_revenue_lak: Optional[float] = None
    net_revenue_lak: Optional[str] = "N/A"
    first_order_date: Optional[str] = None
    last_order_date: Optional[str] = None
    active_days: Optional[int] = None
    active_months: Optional[float] = 1.0
    avg_orders_per_month: Optional[float] = 0.0
    avg_delivered_per_month: Optional[float] = 0.0
    avg_revenue_per_month_lak: Optional[float] = 0.0
    confidence: str = "INSUFFICIENT"
    revenue_source: Optional[str] = None
    revenue_reconciliation: Optional[str] = None


class RecentPeriodMetrics(BaseModel):
    estimated_units: Any = "N/A"
    estimated_revenue_lak: Any = "N/A"
    actual_orders: Any = "N/A"
    actual_revenue_lak: Any = "N/A"
    orders: Any = "N/A"
    revenue_lak: Any = "N/A"


class ProductDetailResponse(BaseModel):
    id: int
    name: str
    name_lao: Optional[str] = None
    name_thai: Optional[str] = None
    name_chinese: Optional[str] = None
    sku: Optional[str] = None
    category: str
    price_lak: float
    supplier_price_cny: Optional[float] = None
    weight_grams: Optional[float] = None
    overall_score: float
    dna_score: float
    dna_match_pct: float
    pattern_match_pct: float
    winner_similarity_pct: float
    novelty_score: float
    novelty_type: str
    competition_level: str
    advertiser_count: Optional[int] = None
    ad_count: Optional[int] = None
    risk_level: str
    risk_confidence: str
    action: str
    target_a_observed_evidence: str
    target_b_potential_score: float
    target_c_meta_ads_evidence: str
    dna_breakdown: Dict[str, float]
    dna_vector: Dict[str, float]
    why_recommended: List[str]
    why_not: List[str]
    similar_historical_products: List[Dict[str, Any]]
    recommended_offer: Optional[str] = None
    recommended_ad_angle: Optional[str] = None
    lao_copywriting: Optional[Dict[str, str]] = None
    lifetime_metrics: Optional[LifetimeMetrics] = None
    actual_recent: Optional[Dict[str, Any]] = None
    estimated_velocity: Optional[Dict[str, Any]] = None
    recent_7d: Optional[RecentPeriodMetrics] = None
    recent_30d: Optional[RecentPeriodMetrics] = None
    recent_90d: Optional[RecentPeriodMetrics] = None
    recent_180d: Optional[RecentPeriodMetrics] = None
    recent_trend: Optional[str] = "Insufficient Data"


class QueueItemCreate(BaseModel):
    product_id: Optional[int] = None
    product_name: str
    sku: Optional[str] = ""
    category: Optional[str] = "General"
    price_lak: Optional[float] = 0.0
    dna_score: Optional[float] = 0.0
    dna_match_pct: Optional[float] = 0.0
    novelty_score: Optional[float] = 0.0
    risk_level: Optional[str] = "LOW"


class BatchCreateRequest(BaseModel):
    batch_name: str
    budget_per_day_usd: float = 10.0
    duration_days: int = 3
    target_market: str = "Laos"
    notes: Optional[str] = ""
    clear_queue: bool = True


class AdsMetricsUpdateRequest(BaseModel):
    spend_usd: float = 0.0
    impressions: int = 0
    clicks: int = 0
    conversations: int = 0
    purchases: int = 0
    revenue_lak: float = 0.0


class ProductStatusUpdateRequest(BaseModel):
    status: str = Field(..., description="WINNER, CONTINUE, or KILL")


class PancakeSummaryResponse(BaseModel):
    is_connected: bool
    lifetime: Dict[str, Any]
    recent: Dict[str, Any]


class PancakeStatsResponse(BaseModel):
    is_connected: bool
    total_products: int
    total_orders: int
    delivered_orders: int
    delivery_rate_pct: float
    return_rate_pct: float
    total_revenue_lak: float
    top_historical_products: List[Dict[str, Any]]
    lifetime: Optional[Dict[str, Any]] = None
    recent: Optional[Dict[str, Any]] = None


class AnalyticsResponse(BaseModel):
    target_separation: Dict[str, Any]
    score_distribution: List[Dict[str, Any]]
    top_winning_patterns: List[Dict[str, Any]]
    losing_blacklist_patterns: List[Dict[str, Any]]
    prediction_gap_calibration: Dict[str, Any]
    actual_test_summary: Dict[str, Any]
