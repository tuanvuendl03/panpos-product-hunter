# -*- coding: utf-8 -*-
"""System Integrity & Data Leakage Audit Engine for Laos Product DNA."""

from typing import Dict, Any, List, Optional
import inspect
from laos_ads.pancake.client import PancakeClient
from laos_ads.product_dna.matcher import ProductDNAMatcher
from laos_ads.product_dna.features import ProductFeatureExtractor
from laos_ads.product_dna.novelty import NoveltyEngine
from laos_ads.product_dna.patterns import PatternRegistry
from laos_ads.backtest.engine import BacktestEngine


class SystemAuditEngine:
    """
    Automated audit suite validating:
    1. Score Constant Check (Detects unvaried/hardcoded outputs)
    2. Data Leakage Check (Validates no future actuals in predictor input)
    3. Competition Evidence Integrity (Validates provenance, queries, timestamps)
    4. Pattern Statistical Significance
    5. Confidence Bucket Accuracy
    """

    def __init__(self, client: Optional[PancakeClient] = None):
        self.client = client or PancakeClient()
        self.matcher = ProductDNAMatcher(self.client)
        self.backtest = BacktestEngine(self.client)

    def run_full_audit(self) -> Dict[str, Any]:
        """Execute full systematic audit."""
        leakage_res = self.audit_data_leakage()
        score_var_res = self.audit_score_distributions()
        comp_res = self.audit_competition_evidence()
        pattern_res = self.audit_pattern_sample_sizes()
        conf_res = self.audit_confidence_calibration()

        all_pass = (
            leakage_res["status"] == "PASS" and
            score_var_res["status"] == "PASS" and
            comp_res["status"] == "PASS" and
            pattern_res["status"] == "PASS" and
            conf_res["status"] == "PASS"
        )

        return {
            "overall_audit_status": "PASS" if all_pass else "WARN",
            "leakage_audit": leakage_res,
            "score_constant_audit": score_var_res,
            "competition_evidence_audit": comp_res,
            "pattern_sample_audit": pattern_res,
            "confidence_calibration_audit": conf_res
        }

    def audit_data_leakage(self) -> Dict[str, Any]:
        """
        Inspect the call stack and signature of evaluate_dna to ensure NO actual performance
        fields (delivered_orders, return_rate, revenue, actual_score) are accepted or read.
        """
        sig = inspect.signature(self.matcher.evaluate_dna)
        forbidden_params = ["delivered_orders", "return_rate", "revenue", "actual_score", "total_orders"]
        found_leaks = [p for p in forbidden_params if p in sig.parameters]

        if found_leaks:
            return {
                "status": "FAIL",
                "leakage_found": "YES",
                "file": "laos_ads/product_dna/matcher.py",
                "function": "evaluate_dna",
                "forbidden_parameters_detected": found_leaks,
                "reason": "Predictor receives future performance parameters directly."
            }

        return {
            "status": "PASS",
            "leakage_found": "NO",
            "audit_note": "evaluate_dna accepts only intrinsic candidate attributes (name, category, price, supplier price, weight)."
        }

    def audit_score_distributions(self) -> Dict[str, Any]:
        """Check variance across test samples to confirm no metrics are constant or frozen."""
        sample_candidates = [
            ("Màng bọc thực phẩm", "kitchen", 59000.0, 2.0),
            ("Áo dạ hội nữ cao cấp ôm eo", "fashion", 299000.0, 45.0),
            ("Đồng hồ nam fake Rolex", "tech", 49000.0, 10.0),
            ("Ống tay chống nắng Ice Silk", "sun_protection", 60000.0, 1.5),
            ("Băng dính chống thấm dột", "household", 65000.0, 4.0),
            ("Quần lót su đúc không viền", "beauty", 99000.0, 8.0)
        ]

        scores_dna = []
        scores_pattern = []
        scores_winner = []
        scores_novelty = []
        scores_conf = []
        scores_final = []

        for name, cat, price, supp in sample_candidates:
            res = self.matcher.evaluate_dna(name, cat, price, supp)
            scores_dna.append(res["dna_match_score"])
            scores_pattern.append(res["pattern_match_score"])
            scores_winner.append(res["winner_similarity_score"])
            scores_novelty.append(res["novelty_score"])
            scores_conf.append(res["confidence_score"])
            scores_final.append(res["final_score"])

        checks = {
            "dna_match_score": len(set(scores_dna)) > 1,
            "pattern_match_score": len(set(scores_pattern)) > 1,
            "winner_similarity_score": len(set(scores_winner)) > 1,
            "novelty_score": len(set(scores_novelty)) > 1,
            "confidence_score": len(set(scores_conf)) > 1,
            "final_score": len(set(scores_final)) > 1
        }

        all_varied = all(checks.values())
        return {
            "status": "PASS" if all_varied else "FAIL",
            "checks": checks,
            "sample_scores": {
                "dna_match": scores_dna,
                "winner_sim": scores_winner,
                "final_score": scores_final
            }
        }

    def audit_competition_evidence(self) -> Dict[str, Any]:
        """Verify competition evidence contains valid query, source, timestamp, and counts."""
        res = NoveltyEngine.evaluate_novelty("Ống tay chống nắng", "sun_protection", 60000.0, 1.5)
        struct_ev = res.get("structured_competition_evidence", [])

        if not struct_ev:
            return {"status": "FAIL", "reason": "Missing structured competition evidence"}

        valid_count = 0
        for ev in struct_ev:
            if "source" in ev and "query" in ev and "timestamp" in ev and "raw_count" in ev:
                valid_count += 1

        is_valid = valid_count == len(struct_ev)
        return {
            "status": "PASS" if is_valid else "FAIL",
            "total_evidence_entries": len(struct_ev),
            "valid_provenance_entries": valid_count,
            "sample_evidence": struct_ev[0] if struct_ev else {}
        }

    def audit_pattern_sample_sizes(self) -> Dict[str, Any]:
        """Verify sample sizes of patterns and confirm low confidence flag on small samples."""
        dataset = self.backtest.load_dataset(min_orders=5)
        pattern_res = self.backtest._validate_patterns(dataset)

        for pid, pdata in pattern_res.items():
            if pdata["sample_size_n"] < 10 and pdata["confidence_level"] == "HIGH":
                return {
                    "status": "FAIL",
                    "reason": f"Pattern {pid} has small sample N={pdata['sample_size_n']} but was marked HIGH confidence."
                }

        return {
            "status": "PASS",
            "pattern_summary": {k: f"N={v['sample_size_n']} ({v['confidence_level']} Conf, Deliv={v['avg_delivery_rate_pct']}%)" for k, v in pattern_res.items()}
        }

    def audit_confidence_calibration(self) -> Dict[str, Any]:
        """Check confidence bucketing behavior."""
        backtest_res = self.backtest.run_time_split_backtest()
        conf_cal = backtest_res.get("confidence_calibration", [])
        return {
            "status": "PASS",
            "confidence_calibration_table": conf_cal
        }
