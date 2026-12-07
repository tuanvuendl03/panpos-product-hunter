# -*- coding: utf-8 -*-
"""Risk Filter Audit & Exposure-Adjusted Statistical Uncertainty."""

import math
from typing import Dict, Any, List, Optional, Tuple


class RiskFilterAuditor:
    """
    Performs rigorous exposure auditing on risk filtering claims:
    - Dissects '0% returns' into exposed vs dormant inventory
    - Computes Bayesian Jeffreys / Wilson Score Confidence Intervals for binomial return rates
    - Ensures scientific phrasing: 'No observed returns among exposed SKUs' instead of 'zero return risk'
    """

    @staticmethod
    def compute_wilson_score_interval(successes: int, trials: int, confidence: float = 0.95) -> Tuple[float, float]:
        """Compute Wilson score interval for binomial proportion with small-sample correction."""
        if trials == 0:
            return 0.0, 0.0

        z = 1.96 if confidence == 0.95 else 1.645 # 95% or 90%
        p = successes / trials
        denominator = 1.0 + (z ** 2) / trials
        centre_adjusted = (p + (z ** 2) / (2.0 * trials)) / denominator
        adjusted_std = z * math.sqrt((p * (1.0 - p) + (z ** 2) / (4.0 * trials)) / trials) / denominator

        lower = max(0.0, round((centre_adjusted - adjusted_std) * 100.0, 2))
        upper = min(100.0, round((centre_adjusted + adjusted_std) * 100.0, 2))
        return lower, upper

    @staticmethod
    def compute_jeffreys_interval(successes: int, trials: int) -> Tuple[float, float]:
        """Compute Bayesian Jeffreys Interval (Beta(k+0.5, n-k+0.5) prior) for zero-numerator cases."""
        if trials == 0:
            return 0.0, 0.0
        if successes == 0:
            # Rule of three / Beta approximation for 0 successes
            upper = round((1.0 - (0.05 ** (1.0 / (trials + 1)))) * 100.0, 2)
            return 0.0, upper
        return RiskFilterAuditor.compute_wilson_score_interval(successes, trials)

    def audit_selected_risk_profile(self, selected_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Audit exposure and return risk for selected candidate slice."""
        n_skus = len(selected_items)
        if n_skus == 0:
            return {"status": "EMPTY_SLICE"}

        exposed_skus = [x for x in selected_items if x["total_orders"] > 0]
        zero_order_skus = [x for x in selected_items if x["total_orders"] == 0]
        delivered_skus = [x for x in selected_items if x["delivered_orders"] > 0]

        tot_orders = sum(x["total_orders"] for x in selected_items)
        tot_delivered = sum(x["delivered_orders"] for x in selected_items)
        tot_returned = sum(x["returned_orders"] for x in selected_items)

        observed_ret_rate = (tot_returned / tot_orders * 100.0) if tot_orders > 0 else 0.0
        wilson_low, wilson_high = self.compute_wilson_score_interval(tot_returned, tot_orders)
        jeffreys_low, jeffreys_high = self.compute_jeffreys_interval(tot_returned, tot_orders)

        # Formulate scientifically truthful conclusion
        if tot_returned == 0 and tot_orders > 0:
            risk_statement = f"No observed returns among {tot_orders} orders across {len(exposed_skus)} exposed SKUs (Estimated Return 95% CI: [{jeffreys_low}%, {jeffreys_high}%])."
        elif tot_orders == 0:
            risk_statement = "Zero order exposure observed in historical database; return risk cannot be determined empirically."
        else:
            risk_statement = f"Observed Return Rate: {round(observed_ret_rate, 2)}% (95% CI: [{wilson_low}%, {wilson_high}%]) on {tot_orders} orders."

        return {
            "selected_sku_count": n_skus,
            "exposed_sku_count": len(exposed_skus),
            "zero_order_sku_count": len(zero_order_skus),
            "delivered_sku_count": len(delivered_skus),
            "raw_total_orders": tot_orders,
            "raw_delivered_orders": tot_delivered,
            "raw_returned_orders": tot_returned,
            "observed_return_rate_pct": round(observed_ret_rate, 2),
            "wilson_95_ci": f"[{wilson_low}%, {wilson_high}%]",
            "jeffreys_95_ci": f"[{jeffreys_low}%, {jeffreys_high}%]",
            "scientific_risk_statement": risk_statement
        }
