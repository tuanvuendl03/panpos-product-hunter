# -*- coding: utf-8 -*-
"""Business Value & Lift Engine with 10,000-Sample Bootstrap Confidence Intervals."""

import statistics
import random
from typing import Dict, Any, List, Optional, Tuple


class BusinessLiftEngine:
    """
    Computes rigorous business lift metrics:
    - Absolute lift (percentage points) and Relative lift (%)
    - Explicit raw numerators and denominators
    - 10,000 bootstrap resamples for empirical 95% Confidence Intervals
    - Zero denominator protection (emits 'N/A')
    """

    @staticmethod
    def calculate_lift(dna_metric: float, baseline_metric: float) -> Dict[str, Any]:
        """Compute relative lift and absolute delta with safety checks."""
        abs_delta = round(dna_metric - baseline_metric, 2)
        if baseline_metric == 0.0 or baseline_metric is None:
            rel_lift = "N/A (Baseline is zero)"
        else:
            rel_lift = round(((dna_metric - baseline_metric) / baseline_metric) * 100.0, 1)

        return {
            "dna_value": dna_metric,
            "baseline_value": baseline_metric,
            "absolute_delta": abs_delta,
            "relative_lift_pct": rel_lift
        }

    @staticmethod
    def bootstrap_lift_ci(
        dna_items: List[Dict[str, Any]],
        baseline_items: List[Dict[str, Any]],
        metric_key: str = "delivery_rate_pct",
        iterations: int = 10000,
        alpha: float = 0.05
    ) -> Dict[str, Any]:
        """
        Run 10,000 bootstrap resamples to construct empirical 95% Confidence Intervals for Lift.
        """
        if not dna_items or not baseline_items:
            return {"point_estimate": "N/A", "ci_95": "N/A"}

        n_dna = len(dna_items)
        n_base = len(baseline_items)

        # Baseline point estimate
        if metric_key == "delivery_rate_pct":
            tot_deliv_dna = sum(x["delivered_orders"] for x in dna_items)
            tot_ord_dna = sum(x["total_orders"] for x in dna_items)
            val_dna = (tot_deliv_dna / tot_ord_dna * 100.0) if tot_ord_dna > 0 else 0.0

            tot_deliv_b = sum(x["delivered_orders"] for x in baseline_items)
            tot_ord_b = sum(x["total_orders"] for x in baseline_items)
            val_base = (tot_deliv_b / tot_ord_b * 100.0) if tot_ord_b > 0 else 0.0
        elif metric_key == "revenue_per_selected_sku":
            val_dna = sum(x["revenue_lak"] for x in dna_items) / n_dna
            val_base = sum(x["revenue_lak"] for x in baseline_items) / n_base
        else:
            val_dna = statistics.mean([x[metric_key] for x in dna_items])
            val_base = statistics.mean([x[metric_key] for x in baseline_items])

        abs_point = round(val_dna - val_base, 2)
        rel_point = round(((val_dna - val_base) / val_base * 100.0), 1) if val_base > 0 else "N/A"

        # Bootstrap sampling
        boot_abs_deltas = []
        boot_rel_lifts = []

        for _ in range(iterations):
            samp_dna = [random.choice(dna_items) for _ in range(n_dna)]
            samp_base = [random.choice(baseline_items) for _ in range(n_base)]

            if metric_key == "delivery_rate_pct":
                d_dna = sum(x["delivered_orders"] for x in samp_dna)
                o_dna = sum(x["total_orders"] for x in samp_dna)
                b_dna = (d_dna / o_dna * 100.0) if o_dna > 0 else 0.0

                d_b = sum(x["delivered_orders"] for x in samp_base)
                o_b = sum(x["total_orders"] for x in samp_base)
                b_base = (d_b / o_b * 100.0) if o_b > 0 else 0.0
            elif metric_key == "revenue_per_selected_sku":
                b_dna = sum(x["revenue_lak"] for x in samp_dna) / n_dna
                b_base = sum(x["revenue_lak"] for x in samp_base) / n_base
            else:
                b_dna = statistics.mean([x[metric_key] for x in samp_dna])
                b_base = statistics.mean([x[metric_key] for x in samp_base])

            delta = b_dna - b_base
            boot_abs_deltas.append(delta)
            if b_base > 0:
                boot_rel_lifts.append((delta / b_base) * 100.0)

        boot_abs_deltas.sort()
        idx_low = int(iterations * (alpha / 2.0))
        idx_high = int(iterations * (1.0 - alpha / 2.0))

        ci_abs_low = round(boot_abs_deltas[idx_low], 2)
        ci_abs_high = round(boot_abs_deltas[idx_high], 2)

        if boot_rel_lifts:
            boot_rel_lifts.sort()
            n_rel = len(boot_rel_lifts)
            ci_rel_low = round(boot_rel_lifts[int(n_rel * (alpha / 2.0))], 1)
            ci_rel_high = round(boot_rel_lifts[int(n_rel * (1.0 - alpha / 2.0))], 1)
            rel_ci_str = f"{rel_point}% [{ci_rel_low}%, {ci_rel_high}%]"
        else:
            rel_ci_str = "N/A"

        return {
            "metric": metric_key,
            "dna_point_estimate": round(val_dna, 2),
            "baseline_point_estimate": round(val_base, 2),
            "absolute_delta": abs_point,
            "absolute_95_ci": f"{abs_point} [{ci_abs_low}, {ci_abs_high}]",
            "relative_lift_pct": rel_point,
            "relative_95_ci": rel_ci_str,
            "bootstrap_iterations": iterations
        }

    def compute_all_lifts_for_slice(
        self,
        dna_slice: List[Dict[str, Any]],
        random_dist: Dict[str, Any],
        price_slice: List[Dict[str, Any]],
        cat_slice: List[Dict[str, Any]],
        iterations: int = 10000
    ) -> Dict[str, Any]:
        """Compute full matrix of lifts and bootstrap CIs for a given K."""
        # 1. Delivery Rate Lift
        tot_deliv_dna = sum(x["delivered_orders"] for x in dna_slice)
        tot_ord_dna = sum(x["total_orders"] for x in dna_slice)
        deliv_dna = (tot_deliv_dna / tot_ord_dna * 100.0) if tot_ord_dna > 0 else 0.0

        deliv_rand_mean = random_dist["delivery_rate_distribution"]["mean"]
        deliv_lift_vs_random = self.calculate_lift(deliv_dna, deliv_rand_mean)

        tot_deliv_p = sum(x["delivered_orders"] for x in price_slice)
        tot_ord_p = sum(x["total_orders"] for x in price_slice)
        deliv_p = (tot_deliv_p / tot_ord_p * 100.0) if tot_ord_p > 0 else 0.0
        deliv_lift_vs_price = self.calculate_lift(deliv_dna, deliv_p)

        tot_deliv_c = sum(x["delivered_orders"] for x in cat_slice)
        tot_ord_c = sum(x["total_orders"] for x in cat_slice)
        deliv_c = (tot_deliv_c / tot_ord_c * 100.0) if tot_ord_c > 0 else 0.0
        deliv_lift_vs_cat = self.calculate_lift(deliv_dna, deliv_c)

        # 2. Return Rate Reduction
        tot_ret_dna = sum(x["returned_orders"] for x in dna_slice)
        ret_dna = (tot_ret_dna / tot_ord_dna * 100.0) if tot_ord_dna > 0 else 0.0
        ret_rand_mean = random_dist["return_rate_distribution"]["mean"]
        ret_red_vs_random = self.calculate_lift(ret_dna, ret_rand_mean)

        tot_ret_p = sum(x["returned_orders"] for x in price_slice)
        ret_p = (tot_ret_p / tot_ord_p * 100.0) if tot_ord_p > 0 else 0.0
        ret_red_vs_price = self.calculate_lift(ret_dna, ret_p)

        # 3. Revenue per SKU
        rev_dna = sum(x["revenue_lak"] for x in dna_slice) / len(dna_slice) if dna_slice else 0.0
        rev_rand = random_dist["revenue_per_sku_distribution"]["mean"]
        rev_lift_vs_random = self.calculate_lift(rev_dna, rev_rand)

        rev_p = sum(x["revenue_lak"] for x in price_slice) / len(price_slice) if price_slice else 0.0
        rev_lift_vs_price = self.calculate_lift(rev_dna, rev_p)

        # 4. Bootstrap CI for Delivery Rate Lift vs Price Only
        boot_deliv_p = self.bootstrap_lift_ci(dna_slice, price_slice, metric_key="delivery_rate_pct", iterations=iterations)

        return {
            "raw_provenance": {
                "dna": {"delivered": tot_deliv_dna, "orders": tot_ord_dna, "delivery_rate_pct": round(deliv_dna, 2), "returns": tot_ret_dna, "return_rate_pct": round(ret_dna, 2)},
                "price": {"delivered": tot_deliv_p, "orders": tot_ord_p, "delivery_rate_pct": round(deliv_p, 2), "returns": tot_ret_p, "return_rate_pct": round(ret_p, 2)},
                "category": {"delivered": tot_deliv_c, "orders": tot_ord_c, "delivery_rate_pct": round(deliv_c, 2)},
                "random_10k": {"delivery_rate_mean_pct": deliv_rand_mean, "return_rate_mean_pct": ret_rand_mean, "revenue_mean_lak": rev_rand}
            },
            "delivery_rate_lift": {
                "vs_fair_random_10k": deliv_lift_vs_random,
                "vs_price_only": deliv_lift_vs_price,
                "vs_category_average": deliv_lift_vs_cat
            },
            "return_rate_reduction": {
                "vs_fair_random_10k": ret_red_vs_random,
                "vs_price_only": ret_red_vs_price
            },
            "revenue_per_sku_lift": {
                "vs_fair_random_10k": rev_lift_vs_random,
                "vs_price_only": rev_lift_vs_price
            },
            "bootstrap_10k_ci": {
                "delivery_lift_vs_price": boot_deliv_p
            }
        }
