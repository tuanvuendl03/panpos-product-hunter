# -*- coding: utf-8 -*-
"""Configuration and market constants for Laos Ads Intelligence & Product DNA."""

import os
from pathlib import Path

# Paths
ROOT_DIR = Path(__file__).parent.parent
DATA_DIR = ROOT_DIR / "data"
REPORTS_DIR = ROOT_DIR / "reports"
DATABASE_PATH = DATA_DIR / "laos_ads.db"

# Ensure runtime directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Currency exchange rates (approximate market benchmark)
# 1 CNY ~ 3,150 LAK | 1 CNY ~ 3,500 VND | 1 THB ~ 650 LAK
EXCHANGE_RATES = {
    "CNY_TO_LAK": float(os.getenv("RATE_CNY_LAK", "3150")),
    "VND_TO_LAK": float(os.getenv("RATE_VND_LAK", "0.90")),
    "THB_TO_LAK": float(os.getenv("RATE_THB_LAK", "650")),
    "USD_TO_LAK": float(os.getenv("RATE_USD_LAK", "22500")),
}

# Laos E-commerce Logistics Benchmarks
LOGISTICS = {
    "AVG_SHIPPING_COST_LAK": int(os.getenv("SHIPPING_COST_LAK", "15000")), # 15k LAK ~ 17k VND
    "AVG_RETURN_RATE_BENCHMARK": 0.10, # Target return rate < 10%
    "DEFAULT_TARGET_MARGIN": 0.60,     # Target gross margin >= 60%
}

# Price brackets for Laos Facebook Ads (in LAK)
PRICE_BRACKETS = {
    "SUPER_BUDGET": (39000, 59000),    # Impulse buy / add-ons
    "SWEET_SPOT": (69000, 119000),     # Highest volume sweet spot for COD
    "PREMIUM_COD": (129000, 249000),   # High margin / electronics / sets
}

# Product DNA Scoring Weights (Configurable)
DNA_SCORING_WEIGHTS = {
    "HISTORICAL_DNA_MATCH": float(os.getenv("WEIGHT_DNA_MATCH", "0.25")),     # 25%
    "LAOS_MARKET_FIT": float(os.getenv("WEIGHT_LAOS_FIT", "0.20")),           # 20%
    "DEMAND": float(os.getenv("WEIGHT_DEMAND", "0.15")),                       # 15%
    "COMPETITION": float(os.getenv("WEIGHT_COMPETITION", "0.15")),             # 15%
    "CREATIVE_POTENTIAL": float(os.getenv("WEIGHT_CREATIVE", "0.10")),         # 10%
    "MARGIN": float(os.getenv("WEIGHT_MARGIN", "0.10")),                       # 10%
    "SHIPPING": float(os.getenv("WEIGHT_SHIPPING", "0.05")),                   # 5%
}

# DNA Feature Thresholds
DNA_THRESHOLDS = {
    "EXCELLENT_DELIVERY_RATE": 80.0,
    "ACCEPTABLE_DELIVERY_RATE": 60.0,
    "LOW_RETURN_RATE": 8.0,
    "CRITICAL_RETURN_RATE": 25.0,
    "SWEET_SPOT_MIN_PRICE_LAK": 49000,
    "SWEET_SPOT_MAX_PRICE_LAK": 129000,
    "MAX_RECOMMENDED_WEIGHT_GRAMS": 350.0
}

# Supported Categories for Laos Ads
SUPPORTED_CATEGORIES = [
    "household",
    "fashion",
    "accessories",
    "beauty",
    "car_accessories",
    "motorcycle_accessories",
    "gadgets",
    "kitchen",
    "sun_protection",
    "problem_solvers",
]
