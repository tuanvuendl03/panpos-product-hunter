# -*- coding: utf-8 -*-
"""7-Factor Market Scoring Engine for Laos Facebook Ads."""

from laos_ads.models import ProductScore, Product
from laos_ads.config import EXCHANGE_RATES, LOGISTICS


class ScoringEngine:
    @staticmethod
    def calculate_score(
        demand_raw: float,              # 0 - 10 (Market search interest, volume)
        competition_raw: float,         # 0 - 10 (10 = saturated, 0 = blue ocean)
        laos_fit_raw: float,            # 0 - 10 (Weather, lifestyle, problem fit)
        creative_potential_raw: float,  # 0 - 10 (Visual hook, before/after demo)
        margin_pct: float,              # e.g. 0.65 (65%)
        weight_grams: float = 200.0,    # Product weight for shipping
        price_lak: float = 89000.0      # Target selling price
    ) -> ProductScore:
        """
        Calculate normalized 7-factor score:
        - Demand: 20%
        - Competition: 20% (Inverted: low competition = high score)
        - Laos Fit: 20%
        - Creative Potential: 15%
        - Margin: 15%
        - Shipping: 5%
        - Impulse Buy: 5%
        """
        # 1. Demand Score (0 - 10)
        demand_score = min(max(demand_raw, 0.0), 10.0)

        # 2. Competition Score (Normalized inverted: less saturation -> higher score)
        comp_score = max(0.0, min(10.0, 10.0 - competition_raw))

        # 3. Laos Fit Score (0 - 10)
        laos_fit_score = min(max(laos_fit_raw, 0.0), 10.0)

        # 4. Creative Score (0 - 10)
        creative_score = min(max(creative_potential_raw, 0.0), 10.0)

        # 5. Margin Score (Based on gross margin percentage)
        # Margin >= 75% -> 10.0, 60% -> 8.0, 50% -> 6.0, <30% -> 2.0
        if margin_pct >= 0.75:
            margin_score = 10.0
        elif margin_pct >= 0.60:
            margin_score = 8.0 + (margin_pct - 0.60) / 0.15 * 2.0
        elif margin_pct >= 0.45:
            margin_score = 6.0 + (margin_pct - 0.45) / 0.15 * 2.0
        elif margin_pct >= 0.30:
            margin_score = 3.0 + (margin_pct - 0.30) / 0.15 * 3.0
        else:
            margin_score = max(0.0, margin_pct * 10)

        # 6. Shipping Score (Weight & fragility)
        # < 150g -> 10.0, < 350g -> 8.5, < 600g -> 6.0, > 1kg -> 3.0
        if weight_grams <= 150:
            shipping_score = 10.0
        elif weight_grams <= 350:
            shipping_score = 8.5
        elif weight_grams <= 600:
            shipping_score = 6.5
        else:
            shipping_score = 4.0

        # 7. Impulse Buy Score (Price bracket for impulse purchase in Laos)
        # 49k - 119k LAK is sweet spot (9.0 - 10.0)
        if 49000 <= price_lak <= 119000:
            impulse_score = 9.5
        elif 119000 < price_lak <= 199000:
            impulse_score = 7.8
        elif price_lak < 49000:
            impulse_score = 8.5 # slightly low ticket for ads
        else:
            impulse_score = 5.5

        # 8. DNA Match Score (Base match 9.0 for qualified candidates)
        dna_match_score = min(10.0, max(6.0, (laos_fit_score + impulse_score) / 2.0))

        scores = ProductScore(
            dna_match_score=round(dna_match_score, 1),
            demand_score=round(demand_score, 1),
            competition_score=round(comp_score, 1),
            laos_fit_score=round(laos_fit_score, 1),
            creative_score=round(creative_score, 1),
            margin_score=round(margin_score, 1),
            shipping_score=round(shipping_score, 1),
            impulse_buy_score=round(impulse_score, 1)
        )
        scores.calculate_overall()
        return scores

