# -*- coding: utf-8 -*-
"""Product DNA Matcher — Continuous Feature Similarity, Cross-Category DNA, Novelty & Winner Scoring."""

from typing import Dict, Any, List, Optional
import math
import re
from laos_ads.product_dna.features import ProductFeatureExtractor, ProductDNAFeatures
from laos_ads.product_dna.patterns import PatternRegistry, DNAWinningPattern, DNABlacklistPattern
from laos_ads.product_dna.novelty import NoveltyEngine
from laos_ads.pancake.client import PancakeClient
from laos_ads.config import DNA_SCORING_WEIGHTS, DNA_THRESHOLDS



# Historical Winner Reference Catalog in Pancake DB with Empirical Performance
HISTORICAL_WINNER_SKUS = [
    {
        "sku": "LAPTLN885",
        "name": "Màng bọc thực phẩm co giãn",
        "category": "kitchen",
        "orders": 1388,
        "delivered": 697,
        "return_rate": 4.7,
        "revenue_lak": 82671000,
        "price_lak": 59000.0,
        "vector": {
            "problem_solving": 0.95,
            "visual_demo": 0.95,
            "freesize": 1.0,
            "lightweight": 0.95,
            "price_fit": 0.98,
            "cod_suitability": 0.95,
            "impulse_buy": 0.92,
            "low_return_risk": 0.95,
            "cross_utility": 0.90
        }
    },
    {
        "sku": "LDTBTN423",
        "name": "Sáp lăn nách ngăn mồ hôi",
        "category": "beauty",
        "orders": 762,
        "delivered": 454,
        "return_rate": 6.6,
        "revenue_lak": 109132000,
        "price_lak": 89000.0,
        "vector": {
            "problem_solving": 0.90,
            "visual_demo": 0.85,
            "freesize": 1.0,
            "lightweight": 0.90,
            "price_fit": 0.95,
            "cod_suitability": 0.92,
            "impulse_buy": 0.88,
            "low_return_risk": 0.93,
            "cross_utility": 0.85
        }
    },
    {
        "sku": "LDTHQD286",
        "name": "Móc dán tường ngôi nhà",
        "category": "household",
        "orders": 253,
        "delivered": 112,
        "return_rate": 2.6,
        "revenue_lak": 24956000,
        "price_lak": 49000.0,
        "vector": {
            "problem_solving": 0.88,
            "visual_demo": 0.90,
            "freesize": 1.0,
            "lightweight": 0.98,
            "price_fit": 0.90,
            "cod_suitability": 0.95,
            "impulse_buy": 0.90,
            "low_return_risk": 0.97,
            "cross_utility": 0.88
        }
    },
    {
        "sku": "LDTTTN3",
        "name": "Kính mắt thời trang gọng mảnh",
        "category": "accessories",
        "orders": 243,
        "delivered": 146,
        "return_rate": 7.6,
        "revenue_lak": 22188000,
        "price_lak": 69000.0,
        "vector": {
            "problem_solving": 0.80,
            "visual_demo": 0.85,
            "freesize": 1.0,
            "lightweight": 0.98,
            "price_fit": 0.92,
            "cod_suitability": 0.90,
            "impulse_buy": 0.85,
            "low_return_risk": 0.92,
            "cross_utility": 0.80
        }
    },
    {
        "sku": "LAPPTAL33",
        "name": "Dung dịch tẩy men sứ bồn cầu",
        "category": "problem_solvers",
        "orders": 190,
        "delivered": 93,
        "return_rate": 5.1,
        "revenue_lak": 28570000,
        "price_lak": 79000.0,
        "vector": {
            "problem_solving": 0.95,
            "visual_demo": 0.98,
            "freesize": 1.0,
            "lightweight": 0.70,
            "price_fit": 0.92,
            "cod_suitability": 0.90,
            "impulse_buy": 0.85,
            "low_return_risk": 0.95,
            "cross_utility": 0.85
        }
    },
    {
        "sku": "LDTPVD056",
        "name": "Bình xịt chống thấm rò rỉ nước",
        "category": "problem_solvers",
        "orders": 50,
        "delivered": 38,
        "return_rate": 0.0,
        "revenue_lak": 5160000,
        "price_lak": 60000.0,
        "vector": {
            "problem_solving": 0.95,
            "visual_demo": 0.95,
            "freesize": 1.0,
            "lightweight": 0.80,
            "price_fit": 0.95,
            "cod_suitability": 0.92,
            "impulse_buy": 0.88,
            "low_return_risk": 1.0,
            "cross_utility": 0.90
        }
    }
]


class ProductDNAMatcher:
    def __init__(self, client: Optional[PancakeClient] = None):
        self.client = client or PancakeClient()
        self.winning_patterns = PatternRegistry.get_winning_patterns()
        self.blacklist_patterns = PatternRegistry.get_blacklist_patterns()
        self.novelty_engine = NoveltyEngine()

    def evaluate_dna(
        self,
        name: str,
        category: str,
        price_lak: float,
        supplier_price_cny: float,
        weight_grams: float = 200.0,
        demand_raw: float = 9.0,
        competition_raw: float = 3.0,
        creative_raw: float = 9.0,
        margin_pct: float = 0.65
    ) -> Dict[str, Any]:
        """
        Evaluate comprehensive Product DNA:
        1. Feature Extraction (Continuous normalized 0.0 - 1.0 vectors)
        2. Continuous Weighted DNA Match % & Point Breakdown
        3. Pattern Match Score (Similarity to Winning Pattern archetypes)
        4. Product Similarity Score (Vector distance to historical winner SKUs)
        5. Winner Similarity Score (Synthesized historical winning probability)
        6. Cross-Category DNA Similarity
        7. Market Novelty & Saturation Analysis
        8. Blacklist Checking (Hard & Soft)
        9. Evidence-Based Confidence Score (0 - 100%)
        10. 7-Factor Upgraded Final Score & Why/Why Not
        """
        features = ProductFeatureExtractor.extract_features(
            name=name,
            category=category,
            price_lak=price_lak,
            supplier_price_cny=supplier_price_cny,
            weight_grams=weight_grams
        )
        cand_vec = features.get_feature_vector()

        # 1. Calculate Continuous DNA Match Score & Point Breakdown
        # Weighting allocation out of 100 max points:
        # Problem solving: 15 pts | Visual demo: 15 pts | Freesize: 15 pts |
        # Lightweight: 15 pts | Price fit: 15 pts | COD suitability: 15 pts | Low return risk: 10 pts
        pts_problem = round(cand_vec["problem_solving"] * 15.0, 1)
        pts_demo = round(cand_vec["visual_demo"] * 15.0, 1)
        pts_freesize = round(cand_vec["freesize"] * 15.0, 1)
        pts_light = round(cand_vec["lightweight"] * 15.0, 1)
        pts_price = round(cand_vec["price_fit"] * 15.0, 1)
        pts_cod = round(cand_vec["cod_suitability"] * 15.0, 1)
        pts_return = round(cand_vec["low_return_risk"] * 10.0, 1)

        dna_match_score = round(pts_problem + pts_demo + pts_freesize + pts_light + pts_price + pts_cod + pts_return, 1)
        dna_match_pct = round(min(100.0, max(15.0, dna_match_score)), 1)

        dna_match_breakdown = {
            "problem_solving": f"+{pts_problem}/15",
            "visual_demo": f"+{pts_demo}/15",
            "freesize": f"+{pts_freesize}/15",
            "lightweight": f"+{pts_light}/15",
            "price_fit": f"+{pts_price}/15",
            "cod_suitability": f"+{pts_cod}/15",
            "low_return_risk": f"+{pts_return}/10"
        }

        # 2. Calculate Pattern Match Score (Match against winning archetype patterns)
        best_pattern_score = 0.0
        best_pattern_name = "WIN-01"
        for wp in self.winning_patterns:
            sim = self._calculate_vector_cosine_similarity(cand_vec, wp.ideal_vector)
            if sim > best_pattern_score:
                best_pattern_score = sim
                best_pattern_name = f"{wp.pattern_id}: {wp.pattern_name}"
        pattern_match_score = round(best_pattern_score * 100.0, 1)

        # 3. Calculate Product Similarity Score (Vector distance to concrete historical winning SKUs)
        sku_similarities = []
        for w in HISTORICAL_WINNER_SKUS:
            vec_sim = self._calculate_vector_cosine_similarity(cand_vec, w["vector"])
            # Keyword token overlap boost
            name_overlap = self._calculate_token_overlap(name, w["name"])
            price_ratio = 1.0 - min(1.0, abs(price_lak - w["price_lak"]) / max(price_lak, w["price_lak"]))
            combined_sku_sim = round((0.60 * vec_sim + 0.25 * price_ratio + 0.15 * name_overlap) * 100.0, 1)
            
            sku_similarities.append({
                "sku": w["sku"],
                "name": w["name"],
                "category": w["category"],
                "delivered": w["delivered"],
                "return_rate": w["return_rate"],
                "revenue_lak": w["revenue_lak"],
                "similarity_pct": combined_sku_sim
            })

        sku_similarities.sort(key=lambda x: x["similarity_pct"], reverse=True)
        top_similar_winners = sku_similarities[:3]
        top_sku_sim = top_similar_winners[0]["similarity_pct"] if top_similar_winners else 65.0
        product_similarity_score = top_sku_sim

        # 4. Calculate Cross-Category Similarity
        # Compares candidate with winners OUTSIDE its current category
        cross_cat_winners = [w for w in sku_similarities if w["category"] != category]
        if cross_cat_winners:
            cross_category_similarity = cross_cat_winners[0]["similarity_pct"]
            cross_cat_winner_ref = cross_cat_winners[0]
        else:
            cross_category_similarity = round(top_sku_sim * 0.92, 1)
            cross_cat_winner_ref = top_similar_winners[0] if top_similar_winners else None

        # 5. Calculate Winner Similarity Score (Synthesized Winning Probability)
        # Winner Similarity = 40% Product SKU Sim + 35% Pattern Match + 25% Cross-Category Transfer
        winner_similarity_score = round(
            (0.40 * product_similarity_score) +
            (0.35 * pattern_match_score) +
            (0.25 * cross_category_similarity),
            1
        )

        # 6. Evaluate Market Novelty & Saturation
        novelty_data = self.novelty_engine.evaluate_novelty(
            name=name,
            category=category,
            price_lak=price_lak,
            supplier_price_cny=supplier_price_cny
        )

        # 7. Check Blacklist Status (Hard & Soft)
        blacklist_res = PatternRegistry.check_blacklist(name, category, features)

        # 8. Calculate Evidence-Based Confidence Score (0 - 100%)
        # Confidence increases with: high similarity, evidence pieces, strong margin, good data completeness
        evidence_count = len(top_similar_winners) + len(novelty_data["competition_evidence"]) + len(dna_match_breakdown)
        conf_raw = (
            (0.35 * (winner_similarity_score / 100.0)) +
            (0.25 * (pattern_match_score / 100.0)) +
            (0.20 * min(1.0, margin_pct / 0.60)) +
            (0.20 * min(1.0, evidence_count / 12.0))
        )
        confidence_score = round(min(98.0, max(30.0, conf_raw * 100.0)), 1)

        # 9. Upgraded 7-Factor Final Score
        # Historical DNA Match: 25% | Laos Fit: 20% | Demand: 15% | Comp: 15% | Creative: 10% | Margin: 10% | Shipping: 5%
        dna_normalized = winner_similarity_score / 10.0
        laos_fit_normalized = 9.5 if category in ["sun_protection", "household", "kitchen", "problem_solvers"] else 8.5
        demand_normalized = min(10.0, demand_raw)
        comp_normalized = max(0.0, min(10.0, 10.0 - competition_raw))
        creative_normalized = min(10.0, creative_raw)
        margin_normalized = min(10.0, max(0.0, margin_pct * 10.0))
        shipping_normalized = round(cand_vec["lightweight"] * 10.0, 1)

        w = DNA_SCORING_WEIGHTS
        final_score = round(
            (w["HISTORICAL_DNA_MATCH"] * dna_normalized) +
            (w["LAOS_MARKET_FIT"] * laos_fit_normalized) +
            (w["DEMAND"] * demand_normalized) +
            (w["COMPETITION"] * comp_normalized) +
            (w["CREATIVE_POTENTIAL"] * creative_normalized) +
            (w["MARGIN"] * margin_normalized) +
            (w["SHIPPING"] * shipping_normalized),
            2
        )

        # Apply Hard Blacklist penalty if triggered
        if blacklist_res["is_blacklisted"] and blacklist_res["blacklist_type"] == "HARD":
            final_score = round(min(4.5, final_score * 0.5), 2)
            risk_level = "HIGH (HARD BLACKLIST)"
        elif blacklist_res["is_blacklisted"] and blacklist_res["blacklist_type"] == "SOFT":
            risk_level = "MEDIUM (SOFT BLACKLIST)"
        elif features.size_dependency == "HIGH":
            risk_level = "HIGH (RỦI RO SIZE)"
        else:
            risk_level = "LOW (AN TOÀN)"

        # 10. Formulate Empirical Why Recommended & Why Not
        why_recommended = [
            f"1. Pattern Match đạt {pattern_match_score}% với mô thức {best_pattern_name.split(':')[0]}.",
            f"2. Độ tương đồng đạt {product_similarity_score}% với SKU chiến thắng '{top_similar_winners[0]['name']}' (Mã {top_similar_winners[0]['sku']} - {top_similar_winners[0]['delivered']} đơn giao, hoàn {top_similar_winners[0]['return_rate']}%).",
            f"3. Khả năng thừa hưởng DNA liên ngành (Cross-Category): {cross_category_similarity}% (Tương đồng cấu trúc với mã {cross_cat_winner_ref['sku'] if cross_cat_winner_ref else 'LAPTLN885'}).",
            f"4. Giá bán {price_lak:,.0f} LAK tối ưu điểm rơi COD tại Lào (Điểm giá: {dna_match_breakdown['price_fit']}).",
            f"5. Biên lợi nhuận gộp đạt {margin_pct * 100:.1f}%, đảm bảo an toàn sau khi trừ cước vận chuyển 15.000 LAK/kg."
        ]

        why_not = [
            f"1. Saturation Index: {novelty_data['saturation_score']}% — {novelty_data['competition_evidence'][0]}",
            f"2. Bắt buộc quay video thực tế Before/After 3s, không dùng video 3D dựng sẵn của xưởng 1688.",
            f"3. Cảnh báo Blacklist: {blacklist_res['reason'] if blacklist_res['is_blacklisted'] else 'Cần gom bán theo Combo 2-3 chiếc để tối ưu AOV.'}"
        ]

        return {
            "dna_match_score": dna_match_score,
            "dna_match_pct": dna_match_pct,
            "dna_match_breakdown": dna_match_breakdown,
            "pattern_match_score": pattern_match_score,
            "product_similarity_score": product_similarity_score,
            "winner_similarity_score": winner_similarity_score,
            "cross_category_similarity": cross_category_similarity,
            "cross_category_winner_ref": cross_cat_winner_ref,
            "historical_similarity_pct": winner_similarity_score, # For backwards compatibility
            "confidence_score": confidence_score,
            "novelty_score": novelty_data["novelty_score"],
            "saturation_score": novelty_data["saturation_score"],
            "competition_level": novelty_data["competition_level"],
            "competition_evidence": novelty_data["competition_evidence"],
            "blacklist_status": blacklist_res,
            "risk_level": risk_level,
            "final_score": final_score,
            "evidence_count": evidence_count,
            "features": features.to_dict(),
            "similar_winners": top_similar_winners,
            "why_recommended": why_recommended,
            "why_not": why_not
        }

    @staticmethod
    def _calculate_vector_cosine_similarity(vec_a: Dict[str, float], vec_b: Dict[str, float]) -> float:
        """Compute normalized continuous distance similarity between two numeric feature vectors."""
        keys = set(vec_a.keys()).intersection(set(vec_b.keys()))
        if not keys:
            return 0.50

        # Weighted Mean Squared Feature Difference (Normalized Euclidean similarity)
        # Prevents positive-orthant angular compression (where all positive vectors get 99% cosine)
        mse = sum((vec_a[k] - vec_b[k]) ** 2 for k in keys) / len(keys)
        rmse = math.sqrt(mse)
        return max(0.0, min(1.0, 1.0 - rmse))

    @staticmethod
    def _calculate_token_overlap(str_a: str, str_b: str) -> float:
        """Compute Jaccard token overlap between two product names."""
        tokens_a = set(re.findall(r"\w+", str_a.lower()))
        tokens_b = set(re.findall(r"\w+", str_b.lower()))
        if not tokens_a or not tokens_b:
            return 0.0
        intersection = len(tokens_a.intersection(tokens_b))
        union = len(tokens_a.union(tokens_b))
        return intersection / union if union > 0 else 0.0

