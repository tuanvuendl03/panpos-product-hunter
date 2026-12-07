# -*- coding: utf-8 -*-
"""Winning, Losing, and Hard/Soft Blacklist Patterns with Archetype Vectors."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from laos_ads.product_dna.features import ProductDNAFeatures


@dataclass
class DNAWinningPattern:
    pattern_id: str
    pattern_name: str
    target_category: str
    core_characteristics: List[str]
    why_it_wins: str
    historical_evidence_skus: List[Dict[str, Any]]
    ideal_price_bracket_lak: str
    recommendation_rule: str
    ideal_vector: Dict[str, float] = field(default_factory=dict)


@dataclass
class DNABlacklistPattern:
    pattern_id: str
    pattern_name: str
    blacklist_type: str  # HARD or SOFT
    target_category: str
    failure_characteristics: List[str]
    why_it_fails: str
    historical_evidence_skus: List[Dict[str, Any]]
    average_return_rate_pct: float
    action_instruction: str


# Backwards compatibility alias
DNALosingPattern = DNABlacklistPattern


class PatternRegistry:
    @staticmethod
    def get_winning_patterns() -> List[DNAWinningPattern]:
        """Winning patterns identified from historical Lao store data with target vector archetypes."""
        return [
            DNAWinningPattern(
                pattern_id="WIN-01",
                pattern_name="Tiện ích Gia đình & Gia dụng Giải quyết Nỗi đau (Problem-Solving Household)",
                target_category="household / kitchen / problem_solvers",
                core_characteristics=[
                    "Giá nhập cực thấp (1 - 6 Tệ)",
                    "Siêu nhẹ (< 200g)",
                    "Không phụ thuộc kích cỡ (Zero size dependency)",
                    "Khả năng demo trực quan 3 giây giải quyết vấn đề",
                    "Nhu cầu thiết yếu hàng ngày",
                    "Tỷ lệ hoàn cực thấp (< 5%)"
                ],
                why_it_wins="Người Lào rất thực tế, thấy sản phẩm giải quyết ngay phiền toái sinh hoạt với giá rẻ (< 100k LAK) là bấm đặt mua COD.",
                historical_evidence_skus=[
                    {"sku": "LAPTLN885", "name": "Màng bọc thực phẩm co giãn", "orders": 1388, "delivered": 697, "return_rate": 4.7, "revenue_lak": 82671000},
                    {"sku": "LAPPTAL33", "name": "Dung dịch tẩy bồn cầu men sứ", "orders": 190, "delivered": 93, "return_rate": 5.1, "revenue_lak": 28570000},
                    {"sku": "LDTPVD056", "name": "Bình xịt chống thấm rò rỉ nước", "orders": 50, "delivered": 38, "return_rate": 0.0, "revenue_lak": 5160000},
                    {"sku": "LDTHQD286", "name": "Móc dán tường ngôi nhà", "orders": 253, "delivered": 112, "return_rate": 2.6, "revenue_lak": 24956000}
                ],
                ideal_price_bracket_lak="59.000 LAK - 99.000 LAK (Combo 2-3 chiếc)",
                recommendation_rule="Ưu tiên cao nhất — Vít ngân sách lớn, tỷ lệ hoàn luôn dưới 6%.",
                ideal_vector={
                    "problem_solving": 0.95,
                    "visual_demo": 0.95,
                    "freesize": 1.0,
                    "lightweight": 0.95,
                    "price_fit": 0.95,
                    "cod_suitability": 0.95,
                    "impulse_buy": 0.90,
                    "low_return_risk": 0.95,
                    "cross_utility": 0.90
                }
            ),
            DNAWinningPattern(
                pattern_id="WIN-02",
                pattern_name="Chăm sóc Cá nhân & Đồ lót Co giãn Kháng khuẩn (Personal Care & Elastic Underwear)",
                target_category="fashion / beauty",
                core_characteristics=[
                    "Vải Ice Silk / Than tre co giãn 4 chiều",
                    "Freesize không lo kích cỡ vòng eo",
                    "Đóng gói túi zip / hộp quà sang trọng",
                    "Đánh trúng nỗi đau thời tiết nóng ẩm tại Lào (mồ hôi, bí bách)",
                    "Mua theo Combo 4-6 chiếc"
                ],
                why_it_wins="Sản phẩm tiếp xúc da cần cảm giác thoáng mát. Khách nhận hàng thấy đóng gói đẹp, vải êm là nhận ngay.",
                historical_evidence_skus=[
                    {"sku": "LDTBTN423", "name": "Sáp lăn nách chống mồ hôi", "orders": 762, "delivered": 454, "return_rate": 6.6, "revenue_lak": 109132000},
                    {"sku": "LDTBHT559", "name": "Quần lót su đúc không viền", "orders": 35, "delivered": 15, "return_rate": 0.0, "revenue_lak": 6285000}
                ],
                ideal_price_bracket_lak="89.000 LAK - 129.000 LAK (Set combo)",
                recommendation_rule="Sản phẩm chủ lực doanh số — Tỷ lệ chốt đơn và mua lại rất cao.",
                ideal_vector={
                    "problem_solving": 0.85,
                    "visual_demo": 0.80,
                    "freesize": 1.0,
                    "lightweight": 0.95,
                    "price_fit": 0.90,
                    "cod_suitability": 0.92,
                    "impulse_buy": 0.88,
                    "low_return_risk": 0.95,
                    "cross_utility": 0.80
                }
            ),
            DNAWinningPattern(
                pattern_id="WIN-03",
                pattern_name="Phụ kiện Thời trang & Chống nắng Đa năng (Sun Protection & Unisex Accessories)",
                target_category="sun_protection / accessories",
                core_characteristics=[
                    "Vải chống tia UV cao cấp UPF50+",
                    "Mũ vành rộng / Ống tay / Kính râm phân cực",
                    "Phù hợp cả nam lẫn nữ đi xe máy ngoài trời",
                    "Trọng lượng siêu nhẹ, cước ship cực rẻ"
                ],
                why_it_wins="Nắng Lào rất gay gắt quanh năm, xe máy là phương tiện chính $\rightarrow$ Nhu cầu bảo vệ da là bắt buộc.",
                historical_evidence_skus=[
                    {"sku": "LDTTTN3", "name": "Kính mắt thời trang gọng mảnh", "orders": 243, "delivered": 146, "return_rate": 7.6, "revenue_lak": 22188000}
                ],
                ideal_price_bracket_lak="69.000 LAK - 119.000 LAK",
                recommendation_rule="Bán quanh năm không lo lỗi mùa vụ tại Lào.",
                ideal_vector={
                    "problem_solving": 0.88,
                    "visual_demo": 0.85,
                    "freesize": 1.0,
                    "lightweight": 0.95,
                    "price_fit": 0.92,
                    "cod_suitability": 0.90,
                    "impulse_buy": 0.85,
                    "low_return_risk": 0.92,
                    "cross_utility": 0.85
                }
            )
        ]

    @staticmethod
    def get_blacklist_patterns() -> List[DNABlacklistPattern]:
        """Hard & Soft Blacklist patterns extracted from historical data."""
        return [
            DNABlacklistPattern(
                pattern_id="HARD-01",
                pattern_name="Quần Áo Dáng Ôm Kén Size Chuẩn (Strict Fitted Apparel)",
                blacklist_type="HARD",
                target_category="fashion",
                failure_characteristics=[
                    "Phụ thuộc size eo/mông/chiều cao",
                    "Chất liệu không co giãn (quần jeans, quần âu)",
                    "Khách nhận hàng mặc thử không vừa $\rightarrow$ Bùng đơn / Hoàn ngay tại chỗ"
                ],
                why_it_fails="Tâm lý khách mua COD khi thử đồ không vừa vặn 100% sẽ từ chối thanh toán. Shop chịu 2 đầu cước giao-hoàn.",
                historical_evidence_skus=[
                    {"sku": "LAPKMA192", "name": "Quần dài nữ dáng ôm", "orders": 414, "delivered": 236, "return_rate": 42.4, "revenue_lak": 78952000},
                    {"sku": "LAPZAN111", "name": "Áo trễ vai croptop ôm", "orders": 155, "delivered": 106, "return_rate": 30.3, "revenue_lak": 22409000},
                    {"sku": "LAPTVA339", "name": "Áo vest nam", "orders": 36, "delivered": 10, "return_rate": 28.6, "revenue_lak": 9611000}
                ],
                average_return_rate_pct=33.8,
                action_instruction="HARD BLACKLIST — Loại bỏ tự động khỏi pipeline, tuyệt đối không chạy ads."
            ),
            DNABlacklistPattern(
                pattern_id="HARD-02",
                pattern_name="Hàng Giả Lập Kỳ Vọng Cao / Công Nghệ Nhái Rẻ Tiền (Expectation Gap Tech)",
                blacklist_type="HARD",
                target_category="gadgets / accessories",
                failure_characteristics=[
                    "Đồng hồ fake giá rẻ, kính có độ viễn/cận may sẵn, loa rè",
                    "Khách mở gói hàng kiểm tra thấy quá khác video $\rightarrow$ Trả hàng ngay"
                ],
                why_it_fails="Tỷ lệ hoàn lên tới 60% - 100% do khách thất vọng về công năng thực tế.",
                historical_evidence_skus=[
                    {"sku": "LDTLXT50M", "name": "Đồng hồ thời trang", "orders": 371, "delivered": 0, "return_rate": 100.0, "revenue_lak": 39598000},
                    {"sku": "LDTHON133", "name": "Kính viễn thị có độ", "orders": 47, "delivered": 0, "return_rate": 100.0, "revenue_lak": 4506000},
                    {"sku": "LDTTUN87Z", "name": "Loa mini giá rẻ", "orders": 24, "delivered": 0, "return_rate": 100.0, "revenue_lak": 2026000}
                ],
                average_return_rate_pct=100.0,
                action_instruction="HARD BLACKLIST — Loại bỏ 100%."
            ),
            DNABlacklistPattern(
                pattern_id="SOFT-01",
                pattern_name="Hàng Thủy Tinh / Gốm Sứ Dễ Vỡ (Fragile Glassware)",
                blacklist_type="SOFT",
                target_category="kitchen / household",
                failure_characteristics=[
                    "Dễ vỡ khi vận chuyển đường bộ gập ghềnh Trung Quốc $\rightarrow$ Lào",
                    "Khách mở hàng thấy sứt mẻ $\rightarrow$ Bắt đền hoàn tiền"
                ],
                why_it_fails="Rủi ro gãy vỡ trong khâu logistics đường dài.",
                historical_evidence_skus=[],
                average_return_rate_pct=22.0,
                action_instruction="SOFT BLACKLIST — Chỉ cho phép nếu nhà cung cấp đóng xốp bóng khí và biên lãi > 70%."
            ),
            DNABlacklistPattern(
                pattern_id="SOFT-02",
                pattern_name="Hàng Cồng Kềnh Quá Khổ > 1kg (Bulky & Heavy Goods)",
                blacklist_type="SOFT",
                target_category="household / furniture",
                failure_characteristics=[
                    "Cước vận chuyển 15.000 LAK/kg ăn mòn toàn bộ lợi nhuận gộp"
                ],
                why_it_fails="Chi phí logistics quá cao so với giá trị đơn hàng.",
                historical_evidence_skus=[],
                average_return_rate_pct=18.0,
                action_instruction="SOFT BLACKLIST — Yêu cầu giá bán tối thiểu > 180.000 LAK."
            )
        ]

    @staticmethod
    def get_losing_patterns() -> List[DNABlacklistPattern]:
        """Backwards compatibility method."""
        return PatternRegistry.get_blacklist_patterns()

    @staticmethod
    def check_blacklist(name: str, category: str, features: ProductDNAFeatures) -> Dict[str, Any]:
        """Check if a candidate product violates Hard or Soft Blacklists."""
        name_lower = name.lower()
        
        # Hard Blacklist Checks
        if features.size_dependency == "HIGH" or any(w in name_lower for w in ["quần dài", "áo vest", "đầm ôm", "váy ôm", "quần bò", "jean"]):
            return {
                "is_blacklisted": True,
                "blacklist_type": "HARD",
                "pattern_id": "HARD-01",
                "reason": "Phụ thuộc form size ôm body kén dáng (Lịch sử hoàn 33% - 42% tại Lào)."
            }
        
        if any(w in name_lower for w in ["đồng hồ fake", "kính cận", "kính viễn", "loa bluetooth 20k", "tai nghe 10k"]):
            return {
                "is_blacklisted": True,
                "blacklist_type": "HARD",
                "pattern_id": "HARD-02",
                "reason": "Khoảng cách kỳ vọng chất lượng quá lớn (Lịch sử hoàn 100% tại Lào)."
            }

        # Soft Blacklist Checks
        if any(w in name_lower for w in ["thủy tinh", "gốm sứ", "bình hoa pha lê"]):
            return {
                "is_blacklisted": True,
                "blacklist_type": "SOFT",
                "pattern_id": "SOFT-01",
                "reason": "Hàng dễ vỡ trong vận chuyển xuyên biên giới (Yêu cầu đóng gói bảo vệ đặc biệt)."
            }

        if features.weight_grams > 1000.0:
            return {
                "is_blacklisted": True,
                "blacklist_type": "SOFT",
                "pattern_id": "SOFT-02",
                "reason": "Trọng lượng > 1kg làm đội chi phí vận chuyển Lào."
            }

        return {
            "is_blacklisted": False,
            "blacklist_type": "NONE",
            "pattern_id": "NONE",
            "reason": "Passed blacklist filter."
        }

