# -*- coding: utf-8 -*-
"""Data models for Laos Ads Intelligence platform."""

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Any
from datetime import datetime


@dataclass
class ProductScore:
    dna_match_score: float = 0.0       # 25% (Historical DNA Match)
    laos_fit_score: float = 0.0        # 20% (Laos Market Fit)
    demand_score: float = 0.0          # 15% (Demand)
    competition_score: float = 0.0     # 15% (Competition)
    creative_score: float = 0.0        # 10% (Creative Potential)
    margin_score: float = 0.0          # 10% (Margin)
    shipping_score: float = 0.0        # 5%  (Shipping)
    impulse_buy_score: float = 0.0     # Backwards compat / feature
    overall_score: float = 0.0         # 0 - 10.0 scale
    actual_performance_score: Optional[float] = None # Calculated from orders, delivered, return, revenue, AOV
    prediction_gap: Optional[float] = None           # Actual Performance Score - Predicted Score


    def calculate_overall(self) -> float:
        """Calculate weighted overall score on a 0-10 scale using config weights."""
        from laos_ads.config import DNA_SCORING_WEIGHTS
        w = DNA_SCORING_WEIGHTS
        self.overall_score = round(
            (w.get("HISTORICAL_DNA_MATCH", 0.25) * self.dna_match_score) +
            (w.get("LAOS_MARKET_FIT", 0.20) * self.laos_fit_score) +
            (w.get("DEMAND", 0.15) * self.demand_score) +
            (w.get("COMPETITION", 0.15) * self.competition_score) +
            (w.get("CREATIVE_POTENTIAL", 0.10) * self.creative_score) +
            (w.get("MARGIN", 0.10) * self.margin_score) +
            (w.get("SHIPPING", 0.05) * self.shipping_score),
            2
        )
        if self.actual_performance_score is not None:
            self.prediction_gap = round(self.actual_performance_score - self.overall_score, 2)
        return self.overall_score


@dataclass
class CompetitorInfo:
    competitor_name: str = ""
    platform: str = "Facebook"  # Facebook, TikTok, Lazada, Shopee
    product_name: str = ""
    price_lak: Optional[float] = None
    offer: str = ""
    creative_type: str = "Video"
    hook: str = ""
    cta: str = ""
    customer_reaction: str = ""
    observed_weakness: str = ""
    observed_strength: str = ""
    source_url: str = ""


@dataclass
class CreativeConcept:
    concept_number: int = 1
    hook: str = ""          # 0-3s
    problem: str = ""       # 3-7s
    demonstration: str = "" # 7-13s
    benefits: str = ""      # 13-17s
    proof: str = ""
    offer: str = ""         # 17-20s
    cta: str = ""
    target_duration: str = "15-25 seconds"
    visual_style: str = "UGC / Problem-Solving Demo"


@dataclass
class CustomerInsight:
    pain_points: List[str] = field(default_factory=list)
    customer_questions: List[str] = field(default_factory=list)
    price_sensitivity: str = "Medium"
    delivery_concerns: str = "Fast shipping to Vientiane & Provinces"
    cod_interest: str = "High (90%+ prefer COD)"
    size_concerns: str = "None (Freesize recommended)"
    color_preferences: List[str] = field(default_factory=list)
    quality_concerns: str = "Real photos/videos verification required"
    trust_concerns: str = "Check goods before paying (COD)"
    source: str = ""


@dataclass
class Product:
    id: Optional[int] = None
    name: str = ""
    name_lao: str = ""
    name_thai: str = ""
    name_chinese: str = ""
    category: str = "general"
    
    # Sources and media
    source_urls: List[str] = field(default_factory=list)
    source_platforms: List[str] = field(default_factory=list)
    source_images: List[str] = field(default_factory=list)
    source_videos: List[str] = field(default_factory=list)

    # Financials
    supplier_price_cny: Optional[float] = None
    supplier_currency: str = "CNY"
    estimated_lao_price_lak: Optional[float] = None
    estimated_cost_lak: Optional[float] = None
    estimated_margin_pct: Optional[float] = None

    # Scores
    scores: ProductScore = field(default_factory=ProductScore)

    # Product DNA Intelligence
    dna_match_pct: float = 0.0
    dna_match_score: float = 0.0
    pattern_match_score: float = 0.0
    product_similarity_score: float = 0.0
    winner_similarity_score: float = 0.0
    cross_category_similarity: float = 0.0
    confidence_score: float = 0.0
    novelty_score: float = 0.0
    saturation_score: float = 0.0
    competition_level: str = "LOW"
    competition_evidence: List[str] = field(default_factory=list)
    dna_match_breakdown: Dict[str, str] = field(default_factory=dict)
    blacklist_status: Dict[str, Any] = field(default_factory=dict)
    
    historical_similarity_pct: float = 0.0
    risk_level: str = "LOW"
    evidence_count: int = 0
    matched_traits: List[str] = field(default_factory=list)
    similar_winners: List[Dict[str, Any]] = field(default_factory=list)
    why_recommended: List[str] = field(default_factory=list)
    why_not: List[str] = field(default_factory=list)
    dna_features: Dict[str, Any] = field(default_factory=dict)

    # Market Intelligence
    competitors: List[CompetitorInfo] = field(default_factory=list)
    customer_insights: CustomerInsight = field(default_factory=CustomerInsight)
    creative_concepts: List[CreativeConcept] = field(default_factory=list)
    
    # Angles & Copywriting
    recommended_offer: str = ""
    recommended_ad_angle: str = ""
    recommendation: str = ""
    
    # Generated Lao Ad Copy
    lao_primary_text: str = ""
    lao_headline: str = ""
    lao_cta: str = ""

    # Timestamps
    first_seen: str = field(default_factory=lambda: datetime.now().isoformat())
    last_seen: str = field(default_factory=lambda: datetime.now().isoformat())
    research_date: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"))

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


