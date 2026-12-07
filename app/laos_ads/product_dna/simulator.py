# -*- coding: utf-8 -*-
"""Controlled Product Selection Simulator for Laos Product DNA Intelligence."""

import random
import statistics
import math
from typing import Dict, Any, List, Optional, Tuple
from laos_ads.pancake.client import PancakeClient
from laos_ads.backtest.engine import BacktestEngine
from laos_ads.product_dna.matcher import ProductDNAMatcher


class ProductSelectionSimulator:
    """
    Simulates real-world product selection decisions (selecting Top K candidates from candidate pool)
    across 6 distinct selection strategies:
    1. Strategy A: Fair Random (10,000 seeds empirical distribution)
    2. Strategy B: Price Only (Price sweet spot heuristic)
    3. Strategy C: Category Average (Train historical category baseline)
    4. Strategy D: Retrospective Historical Delivery Rate (RETROSPECTIVE ORACLE - post-facto hindsight)
    5. Strategy E: Product DNA Intelligence (Pre-purchase structural potential)
    6. Strategy F: Pure Oracle (Upper Bound Reference)
    """

    def __init__(self, client: Optional[PancakeClient] = None):
        self.client = client or PancakeClient()
        self.engine = BacktestEngine(self.client)
        self.matcher = ProductDNAMatcher(self.client)

    def prepare_simulation_data(self, cutoff_date: str = "2026-07-31") -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, float]]:
        """Load and split dataset into Train and Validation candidate pools strictly by time."""
        dataset = self.engine.load_dataset(min_orders=5)
        train_set = [p for p in dataset if p["date"] < cutoff_date]
        val_set = [p for p in dataset if p["date"] >= cutoff_date]

        if not val_set:
            dataset.sort(key=lambda x: x["date"])
            split_idx = int(len(dataset) * 0.70)
            train_set = dataset[:split_idx]
            val_set = dataset[split_idx:]

        train_cat_avg = self.engine._calculate_category_averages(train_set)
        return train_set, val_set, train_cat_avg

    def score_candidate_pool(self, val_set: List[Dict[str, Any]], train_cat_avg: Dict[str, float]) -> List[Dict[str, Any]]:
        """Score every validation candidate across all strategy dimensions (isolated from validation outcomes)."""
        scored_pool = []
        for p in val_set:
            # Predict using Product DNA (only intrinsic features: name, category, price)
            res_dna = self.matcher.evaluate_dna(
                name=p["product_name"],
                category=p["category"],
                price_lak=p["retail_price_lak"],
                supplier_price_cny=5.0
            )

            scored_pool.append({
                "product_code": p["product_code"],
                "product_name": p["product_name"],
                "category": p["category"],
                "retail_price_lak": p["retail_price_lak"],
                "date": p["date"],
                # Ground truth validation outcomes
                "total_orders": p["total_orders"],
                "delivered_orders": p["delivered_orders"],
                "returned_orders": p["returned_orders"],
                "delivery_rate_pct": p["delivery_rate_pct"],
                "return_rate_pct": p["return_rate_pct"],
                "revenue_lak": p["revenue_lak"],
                "actual_score": p["actual_score"],
                "is_winner": p["is_winner"],
                # Strategy Scores
                "score_dna": res_dna["final_score"],
                "score_price": self.engine._score_price_baseline(p["retail_price_lak"]),
                "score_category": train_cat_avg.get(p["category"], 5.0),
                "score_retrospective_oracle": p["delivery_rate_pct"], # Post-facto hindsight
                "score_pure_oracle": p["actual_score"] # Perfect hindsight upper bound
            })
        return scored_pool

    @staticmethod
    def evaluate_selected_slice(selected_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compute complete business, delivery, return, revenue, and risk metrics for a selected slice."""
        n_skus = len(selected_items)
        if n_skus == 0:
            return {
                "selected_sku_count": 0,
                "total_orders": 0,
                "delivered_orders": 0,
                "delivery_rate_pct": 0.0,
                "returned_orders": 0,
                "return_rate_pct": 0.0,
                "total_revenue_lak": 0.0,
                "revenue_per_selected_sku": 0.0,
                "revenue_per_order": 0.0,
                "avg_actual_score": 0.0,
                "winner_count": 0,
                "winner_precision_pct": 0.0,
                "zero_delivery_sku_count": 0,
                "zero_delivery_sku_rate_pct": 0.0,
                "high_return_sku_count": 0,
                "high_return_sku_rate_pct": 0.0,
                "profit_metrics": "NOT_AVAILABLE (No supplier cost in Pancake DB)",
                "opportunity_exposure_note": "Exposure unavailable; results measure observed inventory performance, not demand-normalized product potential."
            }

        tot_orders = sum(x["total_orders"] for x in selected_items)
        tot_delivered = sum(x["delivered_orders"] for x in selected_items)
        tot_returned = sum(x["returned_orders"] for x in selected_items)
        tot_revenue = sum(x["revenue_lak"] for x in selected_items)
        tot_winners = sum(1 for x in selected_items if x["is_winner"])

        deliv_rate = (tot_delivered / tot_orders * 100.0) if tot_orders > 0 else 0.0
        ret_rate = (tot_returned / tot_orders * 100.0) if tot_orders > 0 else 0.0
        rev_per_sku = tot_revenue / n_skus
        rev_per_order = (tot_revenue / tot_orders) if tot_orders > 0 else 0.0
        avg_act_score = statistics.mean([x["actual_score"] for x in selected_items])
        prec_winners = (tot_winners / n_skus * 100.0)

        # Risk metrics
        zero_deliv_skus = sum(1 for x in selected_items if x["delivered_orders"] == 0)
        high_ret_skus = sum(1 for x in selected_items if x["return_rate_pct"] >= 20.0)

        return {
            "selected_sku_count": n_skus,
            "raw_total_orders": tot_orders,
            "raw_delivered_orders": tot_delivered,
            "raw_returned_orders": tot_returned,
            "delivery_rate_pct": round(deliv_rate, 2),
            "return_rate_pct": round(ret_rate, 2),
            "total_revenue_lak": round(tot_revenue, 0),
            "revenue_per_selected_sku": round(rev_per_sku, 0),
            "revenue_per_order": round(rev_per_order, 0),
            "avg_actual_score": round(avg_act_score, 2),
            "winner_count": tot_winners,
            "winner_precision_pct": round(prec_winners, 1),
            "zero_delivery_sku_count": zero_deliv_skus,
            "zero_delivery_sku_rate_pct": round(zero_deliv_skus / n_skus * 100.0, 1),
            "high_return_sku_count": high_ret_skus,
            "high_return_sku_rate_pct": round(high_ret_skus / n_skus * 100.0, 1),
            "profit_metrics": "NOT_AVAILABLE (No supplier cost in Pancake DB)",
            "opportunity_exposure_note": "Exposure unavailable; results measure observed inventory performance, not demand-normalized product potential."
        }

    def run_fair_random_simulation(self, scored_pool: List[Dict[str, Any]], k: int, iterations: int = 10000) -> Dict[str, Any]:
        """Run 10,000 independent random selection seeds to establish empirical distribution."""
        if len(scored_pool) < k:
            k = len(scored_pool)

        deliv_rates = []
        ret_rates = []
        rev_per_skus = []
        actual_scores = []
        precisions = []
        zero_deliv_rates = []

        for _ in range(iterations):
            sampled = random.sample(scored_pool, k)
            metrics = self.evaluate_selected_slice(sampled)
            deliv_rates.append(metrics["delivery_rate_pct"])
            ret_rates.append(metrics["return_rate_pct"])
            rev_per_skus.append(metrics["revenue_per_selected_sku"])
            actual_scores.append(metrics["avg_actual_score"])
            precisions.append(metrics["winner_precision_pct"])
            zero_deliv_rates.append(metrics["zero_delivery_sku_rate_pct"])

        def compute_dist(arr: List[float]) -> Dict[str, float]:
            s = sorted(arr)
            n = len(s)
            mean_val = statistics.mean(s)
            std_val = statistics.stdev(s) if n > 1 else 0.0
            return {
                "mean": round(mean_val, 2),
                "median": round(statistics.median(s), 2),
                "std": round(std_val, 2),
                "p5": round(s[int(n * 0.05)], 2),
                "p25": round(s[int(n * 0.25)], 2),
                "p50": round(s[int(n * 0.50)], 2),
                "p75": round(s[int(n * 0.75)], 2),
                "p95": round(s[int(n * 0.95)], 2),
                "ci_95_lower": round(s[int(n * 0.025)], 2),
                "ci_95_upper": round(s[int(n * 0.975)], 2)
            }

        return {
            "strategy": "Strategy A: Fair Random",
            "k": k,
            "iterations": iterations,
            "delivery_rate_distribution": compute_dist(deliv_rates),
            "return_rate_distribution": compute_dist(ret_rates),
            "revenue_per_sku_distribution": compute_dist(rev_per_skus),
            "actual_score_distribution": compute_dist(actual_scores),
            "winner_precision_distribution": compute_dist(precisions),
            "zero_delivery_rate_distribution": compute_dist(zero_deliv_rates)
        }

    def run_multi_k_simulation(self, cutoff_date: str = "2026-07-31", k_values: Optional[List[int]] = None, random_iterations: int = 10000) -> Dict[str, Any]:
        """
        Run full simulation comparing all 6 strategies for K = 5, 10, 20, 50.
        """
        if k_values is None:
            k_values = [5, 10, 20, 50]

        train_set, val_set, train_cat_avg = self.prepare_simulation_data(cutoff_date=cutoff_date)
        scored_pool = self.score_candidate_pool(val_set, train_cat_avg)

        strategies = [
            ("Strategy B: Price Only", "score_price", "Heuristic baseline favoring Lao price sweet spot 50k-100k LAK"),
            ("Strategy C: Category Average", "score_category", "Train historical category average performance score"),
            ("Strategy D: Retrospective Historical Delivery Rate", "score_retrospective_oracle", "RETROSPECTIVE ORACLE (Post-facto hindsight reference, not deployable pre-purchase)"),
            ("Strategy E: Product DNA Intelligence", "score_dna", "Multi-dimensional Product DNA Potential & Risk Engine"),
            ("Strategy F: Pure Oracle Upper Bound", "score_pure_oracle", "Theoretical Upper Bound (Perfect hindsight ranking by actual score)")
        ]

        results_by_k = {}
        for k in k_values:
            k_eff = min(k, len(scored_pool))
            
            # 1. Evaluate Fair Random over 10,000 seeds
            rand_res = self.run_fair_random_simulation(scored_pool, k=k_eff, iterations=random_iterations)
            
            # 2. Evaluate Deterministic Strategies
            deterministic_results = {}
            for strat_name, score_field, desc in strategies:
                sorted_items = sorted(scored_pool, key=lambda x: x[score_field], reverse=True)
                selected_slice = sorted_items[:k_eff]
                eval_metrics = self.evaluate_selected_slice(selected_slice)
                eval_metrics["description"] = desc
                eval_metrics["strategy_type"] = "RETROSPECTIVE_ORACLE" if "RETROSPECTIVE" in strat_name or "Oracle" in strat_name else "DEPLOYABLE_PRE_PURCHASE"
                deterministic_results[strat_name] = eval_metrics

            results_by_k[f"K_{k}"] = {
                "k": k_eff,
                "candidate_pool_size": len(scored_pool),
                "random_baseline_10k": rand_res,
                "deterministic_strategies": deterministic_results
            }

        return {
            "simulation_period": f"Validation >= {cutoff_date}",
            "train_size": len(train_set),
            "validation_pool_size": len(scored_pool),
            "total_winners_in_validation": sum(1 for x in scored_pool if x["is_winner"]),
            "k_slices": results_by_k
        }
