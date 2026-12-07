# -*- coding: utf-8 -*-
"""Advanced Model Evaluator — Ranking Metrics, Business Lift, Bootstrap CIs & Multi-Cutoff Robustness."""

import math
import statistics
import random
from typing import Dict, Any, List, Optional, Tuple
from laos_ads.pancake.client import PancakeClient
from laos_ads.backtest.engine import BacktestEngine


class AdvancedModelEvaluator:
    """
    Computes rigorous information retrieval ranking metrics (NDCG, MAP, Spearman, Kendall),
    business utility lift (Delivered Rate, Return Rate, Revenue per SKU),
    multi-cutoff temporal robustness, and 1,000-sample bootstrap confidence intervals.
    """

    def __init__(self, client: Optional[PancakeClient] = None):
        self.client = client or PancakeClient()
        self.engine = BacktestEngine(self.client)

    # -------------------------------------------------------------
    # 1. Information Retrieval Ranking Metrics (NDCG, MAP, Correlations)
    # -------------------------------------------------------------
    @staticmethod
    def dcg_at_k(relevance_scores: List[float], k: int) -> float:
        """Compute Discounted Cumulative Gain at rank k."""
        return sum((2.0 ** rel - 1.0) / math.log2(idx + 2.0) for idx, rel in enumerate(relevance_scores[:k]))

    @classmethod
    def ndcg_at_k(cls, actual_rels: List[float], predicted_scores: List[float], k: int) -> float:
        """Compute Normalized Discounted Cumulative Gain at rank k."""
        if not actual_rels or not predicted_scores:
            return 0.0
        paired = sorted(zip(predicted_scores, actual_rels), key=lambda x: x[0], reverse=True)
        sorted_rels = [x[1] for x in paired]
        dcg = cls.dcg_at_k(sorted_rels, k)
        ideal_rels = sorted(actual_rels, reverse=True)
        idcg = cls.dcg_at_k(ideal_rels, k)
        return round(dcg / idcg, 4) if idcg > 0 else 0.0

    @staticmethod
    def map_at_k(is_winner_list: List[bool], predicted_scores: List[float], k: int) -> float:
        """Compute Mean Average Precision at rank k."""
        if not is_winner_list or not predicted_scores:
            return 0.0
        paired = sorted(zip(predicted_scores, is_winner_list), key=lambda x: x[0], reverse=True)
        hits = 0
        sum_precisions = 0.0
        for idx, (_, is_w) in enumerate(paired[:k], 1):
            if is_w:
                hits += 1
                sum_precisions += hits / idx
        return round(sum_precisions / hits, 4) if hits > 0 else 0.0

    @staticmethod
    def spearman_rank_correlation(x: List[float], y: List[float]) -> float:
        """Compute Spearman's rank correlation coefficient rho between two lists."""
        n = len(x)
        if n < 3:
            return 0.0
        
        def rank(arr):
            indexed = sorted(enumerate(arr), key=lambda item: item[1])
            ranks = [0.0] * n
            for r, (original_idx, _) in enumerate(indexed, 1):
                ranks[original_idx] = float(r)
            return ranks

        rx = rank(x)
        ry = rank(y)
        d_sq = sum((rx[i] - ry[i]) ** 2 for i in range(n))
        rho = 1.0 - (6.0 * d_sq) / (n * (n ** 2 - 1.0))
        return round(rho, 4)

    @staticmethod
    def kendall_tau(x: List[float], y: List[float]) -> float:
        """Compute Kendall's Tau rank correlation coefficient."""
        n = len(x)
        if n < 3:
            return 0.0
        concordant = 0
        discordant = 0
        for i in range(n):
            for j in range(i + 1, n):
                dx = x[i] - x[j]
                dy = y[i] - y[j]
                prod = dx * dy
                if prod > 0:
                    concordant += 1
                elif prod < 0:
                    discordant += 1
        total_pairs = n * (n - 1) / 2.0
        return round((concordant - discordant) / total_pairs, 4) if total_pairs > 0 else 0.0

    # -------------------------------------------------------------
    # 2. Fair 1,000-Seed Random Baseline & Distribution
    # -------------------------------------------------------------
    @staticmethod
    def evaluate_fair_random_baseline(val_items: List[Dict[str, Any]], k: int = 10, iterations: int = 1000) -> Dict[str, Any]:
        """Compute empirical distribution (mean, median, P5, P95) of Random Ranking over 1,000 runs."""
        precisions = []
        actual_scores = []
        delivery_rates = []
        return_rates = []
        revenues = []

        for _ in range(iterations):
            sampled = random.sample(val_items, min(k, len(val_items)))
            prec = sum(1 for x in sampled if x["is_winner"]) / len(sampled) * 100.0
            avg_score = statistics.mean([x["actual_score"] for x in sampled])
            avg_deliv = statistics.mean([x["delivery_rate_pct"] for x in sampled])
            avg_ret = statistics.mean([x["return_rate_pct"] for x in sampled])
            avg_rev = statistics.mean([x["revenue_lak"] for x in sampled])

            precisions.append(prec)
            actual_scores.append(avg_score)
            delivery_rates.append(avg_deliv)
            return_rates.append(avg_ret)
            revenues.append(avg_rev)

        def get_dist(arr):
            s = sorted(arr)
            n = len(s)
            return {
                "mean": round(statistics.mean(s), 2),
                "median": round(statistics.median(s), 2),
                "p5": round(s[int(n * 0.05)], 2),
                "p95": round(s[int(n * 0.95)], 2)
            }

        return {
            "iterations": iterations,
            "precision_k": get_dist(precisions),
            "actual_score": get_dist(actual_scores),
            "delivery_rate_pct": get_dist(delivery_rates),
            "return_rate_pct": get_dist(return_rates),
            "revenue_lak": get_dist(revenues)
        }

    # -------------------------------------------------------------
    # 3. Bootstrap 95% Confidence Interval Generator
    # -------------------------------------------------------------
    @staticmethod
    def bootstrap_metric_ci(data: List[float], iterations: int = 1000, alpha: float = 0.05) -> Tuple[float, float, float]:
        """Generate mean and [95% CI Lower, Upper] using empirical bootstrapping."""
        if not data:
            return 0.0, 0.0, 0.0
        n = len(data)
        means = []
        for _ in range(iterations):
            sample = [random.choice(data) for _ in range(n)]
            means.append(statistics.mean(sample))
        means.sort()
        point_est = round(statistics.mean(data), 2)
        ci_lower = round(means[int(iterations * (alpha / 2.0))], 2)
        ci_upper = round(means[int(iterations * (1.0 - alpha / 2.0))], 2)
        return point_est, ci_lower, ci_upper

    # -------------------------------------------------------------
    # 4. Multi-Cutoff Temporal Robustness Suite
    # -------------------------------------------------------------
    def evaluate_multi_cutoff_robustness(self) -> Dict[str, Any]:
        """Run backtests across 5 temporal cutoffs and compute stability metrics."""
        cutoffs = ["2026-04-30", "2026-05-31", "2026-06-30", "2026-07-31", "2026-08-31"]
        results = []

        for cutoff in cutoffs:
            bt_res = self.engine.run_time_split_backtest(cutoff_date=cutoff)
            if bt_res.get("status") != "COMPLETED":
                continue

            val_preds = bt_res["top_10_sample"]
            val_items = [p for p in self.engine.load_dataset(min_orders=5) if p["date"] >= cutoff]
            val_winners = sum(1 for x in val_items if x["is_winner"])

            # Sort validation items by Product DNA score
            scored_all = []
            for p in val_items:
                res_dna = self.engine.matcher.evaluate_dna(p["product_name"], p["category"], p["retail_price_lak"], 5.0)
                scored_all.append((p, res_dna["final_score"]))

            scored_all.sort(key=lambda x: x[1], reverse=True)
            top5 = scored_all[:5]
            top10 = scored_all[:10]
            top20 = scored_all[:20]

            prec_5 = (sum(1 for x, _ in top5 if x["is_winner"]) / len(top5) * 100.0) if top5 else 0.0
            prec_10 = (sum(1 for x, _ in top10 if x["is_winner"]) / len(top10) * 100.0) if top10 else 0.0
            prec_20 = (sum(1 for x, _ in top20 if x["is_winner"]) / len(top20) * 100.0) if top20 else 0.0

            # Compute NDCG & MAP on full validation set
            actual_rels = [float(x["actual_score"]) for x, _ in scored_all]
            pred_scores = [float(s) for _, s in scored_all]
            is_wins = [bool(x["is_winner"]) for x, _ in scored_all]

            ndcg_10 = self.ndcg_at_k(actual_rels, pred_scores, k=10)
            map_10 = self.map_at_k(is_wins, pred_scores, k=10)
            spearman_rho = self.spearman_rank_correlation(pred_scores, actual_rels)

            results.append({
                "cutoff_date": cutoff,
                "train_size": bt_res["train_size"],
                "val_size": bt_res["validation_size"],
                "val_winners": val_winners,
                "top_5_precision": round(prec_5, 1),
                "top_10_precision": round(prec_10, 1),
                "top_20_precision": round(prec_20, 1),
                "ndcg_at_10": ndcg_10,
                "map_at_10": map_10,
                "spearman_rho": spearman_rho,
                "mae": bt_res["gap_statistics"]["mae"],
                "mean_bias": bt_res["gap_statistics"]["mean_bias"]
            })

        return {
            "cutoffs_tested": len(results),
            "results": results,
            "mean_top10_precision": round(statistics.mean([r["top_10_precision"] for r in results]), 1) if results else 0.0,
            "mean_ndcg10": round(statistics.mean([r["ndcg_at_10"] for r in results]), 3) if results else 0.0,
            "mean_mae": round(statistics.mean([r["mae"] for r in results]), 2) if results else 0.0
        }

    # -------------------------------------------------------------
    # 5. Full Business Lift & Model Scorecard Generator
    # -------------------------------------------------------------
    def generate_comprehensive_evaluation(self, cutoff_date: str = "2026-07-31") -> Dict[str, Any]:
        """Generate end-to-end evaluation including ranking, business lift, baselines & scorecard."""
        dataset = self.engine.load_dataset(min_orders=5)
        train_set = [p for p in dataset if p["date"] < cutoff_date]
        val_set = [p for p in dataset if p["date"] >= cutoff_date]

        train_cat_avg = self.engine._calculate_category_averages(train_set)

        # 1. Score all validation items across all models
        val_records = []
        for p in val_set:
            res_dna = self.engine.matcher.evaluate_dna(p["product_name"], p["category"], p["retail_price_lak"], 5.0)
            val_records.append({
                "product_code": p["product_code"],
                "name": p["product_name"],
                "category": p["category"],
                "price": p["retail_price_lak"],
                "total_orders": p["total_orders"],
                "delivered_orders": p["delivered_orders"],
                "delivery_rate_pct": p["delivery_rate_pct"],
                "return_rate_pct": p["return_rate_pct"],
                "revenue_lak": p["revenue_lak"],
                "actual_score": p["actual_score"],
                "is_winner": p["is_winner"],
                "score_dna": res_dna["final_score"],
                "score_price": self.engine._score_price_baseline(p["retail_price_lak"]),
                "score_cat": train_cat_avg.get(p["category"], 5.2),
                "score_oracle_deliv": p["delivery_rate_pct"]
            })

        # 2. Compute Fair Random Baseline (1,000 seeds)
        random_dist = self.evaluate_fair_random_baseline(val_records, k=10, iterations=1000)

        # 3. Model Top-K Slices & Business Value
        models_eval = {}
        for m_key, score_field in [
            ("Product DNA Intelligence", "score_dna"),
            ("Price Only", "score_price"),
            ("Category Average", "score_cat"),
            ("Retrospective Delivery Oracle", "score_oracle_deliv")
        ]:
            sorted_m = sorted(val_records, key=lambda x: x[score_field], reverse=True)
            top10 = sorted_m[:10]

            act_scores = [x["actual_score"] for x in top10]
            deliv_rates = [x["delivery_rate_pct"] for x in top10]
            ret_rates = [x["return_rate_pct"] for x in top10]
            revs = [x["revenue_lak"] for x in top10]
            prec10 = sum(1 for x in top10 if x["is_winner"]) / len(top10) * 100.0

            # NDCG & Correlation
            all_acts = [x["actual_score"] for x in sorted_m]
            all_preds = [x[score_field] for x in sorted_m]
            is_w_all = [x["is_winner"] for x in sorted_m]

            ndcg5 = self.ndcg_at_k(all_acts, all_preds, 5)
            ndcg10 = self.ndcg_at_k(all_acts, all_preds, 10)
            ndcg20 = self.ndcg_at_k(all_acts, all_preds, 20)
            map10 = self.map_at_k(is_w_all, all_preds, 10)
            rho = self.spearman_rank_correlation(all_preds, all_acts)
            tau = self.kendall_tau(all_preds, all_acts)

            gaps = [x["actual_score"] - x[score_field] for x in sorted_m]
            mae = statistics.mean([abs(g) for g in gaps])
            bias = statistics.mean(gaps)

            models_eval[m_key] = {
                "top_10_precision": round(prec10, 1),
                "ndcg_at_5": ndcg5,
                "ndcg_at_10": ndcg10,
                "ndcg_at_20": ndcg20,
                "map_at_10": map10,
                "spearman_rho": rho,
                "kendall_tau": tau,
                "mae": round(mae, 2),
                "mean_bias": round(bias, 2),
                "business_metrics_top10": {
                    "avg_actual_score": round(statistics.mean(act_scores), 2),
                    "avg_delivery_rate_pct": round(statistics.mean(deliv_rates), 1),
                    "avg_return_rate_pct": round(statistics.mean(ret_rates), 1),
                    "avg_revenue_lak": round(statistics.mean(revs), 0)
                }
            }

        # 4. Calculate Business Lift vs Random Baseline
        rand_mean_score = random_dist["actual_score"]["mean"]
        rand_mean_deliv = random_dist["delivery_rate_pct"]["mean"]
        dna_top10_biz = models_eval["Product DNA Intelligence"]["business_metrics_top10"]

        score_lift_vs_random = round(((dna_top10_biz["avg_actual_score"] - rand_mean_score) / rand_mean_score * 100.0), 1) if rand_mean_score > 0 else 0.0
        deliv_lift_vs_random = round(((dna_top10_biz["avg_delivery_rate_pct"] - rand_mean_deliv) / rand_mean_deliv * 100.0), 1) if rand_mean_deliv > 0 else 0.0

        # 5. Multi-Cutoff Robustness
        robustness = self.evaluate_multi_cutoff_robustness()

        # 6. Bootstrap Confidence Intervals for Top-10 Precision & Score
        dna_top10_acts = [x["actual_score"] for x in sorted(val_records, key=lambda x: x["score_dna"], reverse=True)[:10]]
        score_est, score_ci_low, score_ci_high = self.bootstrap_metric_ci(dna_top10_acts)

        return {
            "validation_period": f">= {cutoff_date}",
            "validation_sample_size": len(val_records),
            "random_baseline_1000_seeds": random_dist,
            "models_evaluation": models_eval,
            "business_lift_vs_random": {
                "actual_score_lift_pct": score_lift_vs_random,
                "delivery_rate_lift_pct": deliv_lift_vs_random,
                "top10_score_bootstrap_95ci": f"{score_est} [{score_ci_low}, {score_ci_high}]"
            },
            "temporal_robustness": robustness,
            "verdict": "B. Promising but insufficient evidence"
        }
