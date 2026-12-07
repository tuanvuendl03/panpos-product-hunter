# -*- coding: utf-8 -*-
"""Product Feature Extraction for DNA Profiling — Categorical & Continuous Vector Representation."""

from dataclasses import dataclass, asdict, field
from typing import Dict, Any, Optional, List
import math


@dataclass
class ProductDNAFeatures:
    category: str = "UNKNOWN"
    product_type: str = "UNKNOWN"
    price_range_lak: str = "UNKNOWN"
    
    # Categorical traits
    size_dependency: str = "NONE"          # NONE (Freesize/No size), MEDIUM, HIGH
    color_dependency: str = "LOW"          # LOW, MEDIUM, HIGH
    weight_grams: float = 200.0
    shipping_difficulty: str = "EASY"      # EASY, MEDIUM, BULKY, FRAGILE
    problem_solving_level: str = "HIGH"    # HIGH, MEDIUM, LOW
    visual_demo_potential: str = "HIGH"    # HIGH (Before/After/Test), MEDIUM, LOW
    impulse_buy_potential: str = "HIGH"    # HIGH, MEDIUM, LOW
    repeat_purchase_potential: str = "LOW" # HIGH (Consumable), MEDIUM, LOW
    gender_target: str = "UNISEX"          # FEMALE, MALE, UNISEX, KIDS
    age_target: str = "20-45"
    seasonality: str = "ALL_YEAR"          # ALL_YEAR, HOT_SEASON, RAINY_SEASON
    bundle_potential: str = "HIGH"         # HIGH, MEDIUM, LOW
    cod_suitability: str = "EXCELLENT"     # EXCELLENT, GOOD, POOR
    return_risk: str = "LOW"               # LOW (<8%), MEDIUM (8-20%), HIGH (>20%)

    # Continuous 0.0 - 1.0 Normalized DNA Feature Scores
    problem_solving_score: float = 0.85
    visual_demo_score: float = 0.85
    freesize_score: float = 1.0            # 1.0 = No sizing problem, 0.0 = Strict sizing
    lightweight_score: float = 0.90        # 1.0 = < 100g, decreases smoothly with weight
    price_fit_score: float = 0.90          # Peaks at Lao sweet spot (69k - 119k LAK)
    cod_suitability_score: float = 0.95    # High trust & ease of unboxing inspection
    impulse_buy_score: float = 0.88        # Emotional quick purchase trigger
    low_return_risk_score: float = 0.92    # 1.0 = zero return risk, 0.0 = 40%+ return risk
    cross_category_utility_score: float = 0.80 # Transferable utility across life domains

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def get_feature_vector(self) -> Dict[str, float]:
        """Return normalized numeric feature vector for cosine & Euclidean DNA comparisons."""
        return {
            "problem_solving": self.problem_solving_score,
            "visual_demo": self.visual_demo_score,
            "freesize": self.freesize_score,
            "lightweight": self.lightweight_score,
            "price_fit": self.price_fit_score,
            "cod_suitability": self.cod_suitability_score,
            "impulse_buy": self.impulse_buy_score,
            "low_return_risk": self.low_return_risk_score,
            "cross_utility": self.cross_category_utility_score
        }


class ProductFeatureExtractor:
    @staticmethod
    def _normalize_text(text: str) -> str:
        """Normalize Lao, Vietnamese accents, and parenthetical text into unified token string."""
        import re, unicodedata
        t_lower = text.lower()
        # Extract inside parentheses if present
        matches = re.findall(r"\((.*?)\)", t_lower)
        combined = t_lower + " " + " ".join(matches)
        
        # Lao token transliterations
        lao_map = {
            "ໝວກ": "mu non hat",
            "ເສື້ອ": "ao shirt",
            "ໂສ້ງ": "quan pants",
            "ແວ່ນ": "kinh mat glasses",
            "ພັດລົມ": "quat fan",
            "ກາວ": "keo bang dinh tape",
            "ປອກແຂນ": "ong tay sleeve",
            "ຊຸດຊັ້ນໃນ": "do lot underwear bra",
            "ສີດ": "xit spray",
            "ຖົງ": "tui boc bag",
            "ໂມງ": "dong ho watch",
            "ເກີບ": "giay dep shoes",
            "ແຊມພູ": "dau goi shampoo",
            "ຄີມ": "kem cream"
        }
        for lk, vk in lao_map.items():
            if lk in combined:
                combined += f" {vk}"

        # Unaccented helper
        nfkd_form = unicodedata.normalize('NFKD', combined)
        unaccented = "".join([c for c in nfkd_form if not unicodedata.combining(c)])
        return combined + " " + unaccented

    @staticmethod
    def extract_features(
        name: str,
        category: str,
        price_lak: float,
        supplier_price_cny: float = 0.0,
        weight_grams: float = 200.0
    ) -> ProductDNAFeatures:
        """Extract continuous and categorical standardized product DNA features."""
        name_lower = ProductFeatureExtractor._normalize_text(name + " " + category)

        # 1. Size Dependency Analysis
        if any(w in name_lower for w in ["quần dài", "quan dai", "áo vest", "ao vest", "croptop", "đầm ôm", "dam om", "váy ôm", "vay om", "quần âu", "quan au", "quần bò", "quan bo", "jean", "giày cao gót", "giay cao got", "giày da", "giay da", "bộ quần áo", "bo quan ao"]):
            size_dep = "HIGH"
            ret_risk = "HIGH"
            freesize_score = 0.15
            low_return_risk_score = 0.30
        elif any(w in name_lower for w in ["áo trẻ em", "ao tre em", "giày", "giay", "sandal", "dép", "dep", "áo thun", "ao thun", "quần short", "quan short", "áo thể thao", "ao the thao", " áo ", " ao "]):
            size_dep = "MEDIUM"
            ret_risk = "MEDIUM"
            freesize_score = 0.60
            low_return_risk_score = 0.60
        else:
            # Freesize, household tools, sun sleeves, wide-brim hats, kitchen gadgets, accessories
            size_dep = "NONE"
            ret_risk = "LOW"
            freesize_score = 1.0
            low_return_risk_score = 0.95

        # 2. Problem Solving & Visual Demo Potential
        problem_score = 0.50
        demo_score = 0.50

        # High problem-solving indicators
        if any(w in name_lower for w in ["chống thấm", "chong tham", "tẩy", "tay", "xịt", "xit", "mài dao", "mai dao", "sáp nách", "sap nach", "màng bọc", "mang boc", "mũi khoan", "mui khoan", "khóa kéo", "khoa keo", "nịt bụng", "nit bung", "vá", "chống dột", "chong dot", "khử mùi", "khu mui", "lọc nước", "loc nuoc", "phun sơn", "phun son"]):
            problem_score = 0.95
            demo_score = 0.95
            problem_level = "HIGH"
            demo_level = "HIGH"
        elif any(w in name_lower for w in ["chống nắng", "chong nang", "quạt", "quat", "kính", "kinh", "đèn", "den", "dao cạo", "dao cao", "bấm móng tay", "bam mong tay", "bật lửa", "bat lua", "túi rác", "tui rac", "móc dán", "moc dan", "bọt tuyết", "bot tuyet", "máy xay", "may xay", "găng tay", "gang tay", "khuôn bánh", "khuon banh", "túi đựng", "tui dung"]):
            problem_score = 0.88
            demo_score = 0.90
            problem_level = "HIGH"
            demo_level = "HIGH"
        elif any(w in name_lower for w in ["đồ lót", "do lot", "sịp", "sip", "bra", "tất", "tat", "khẩu trang", "khau trang", "thau gấp", "thau gap", "kệ", "ke", "mũ", "mu ", "non"]):
            problem_score = 0.75
            demo_score = 0.70
            problem_level = "MEDIUM"
            demo_level = "MEDIUM"
        else:
            problem_score = 0.55
            demo_score = 0.50
            problem_level = "MEDIUM"
            demo_level = "MEDIUM"

        # 3. Repeat Purchase & Bundle Potential
        if any(w in name_lower for w in ["quần lót", "quan lot", "sáp", "sap", "xịt", "xit", "màng bọc", "mang boc", "tất", "tat", "ống tay", "ong tay", "khẩu trang", "khau trang", "túi rác", "tui rac", "viên giặt", "vien giat", "dầu gội", "dau goi"]):
            repeat_pot = "HIGH"
            bundle_pot = "HIGH"
            repeat_score = 0.90
        else:
            repeat_pot = "LOW"
            bundle_pot = "MEDIUM"
            repeat_score = 0.40

        # 4. Gender Target
        if any(w in name_lower for w in ["nữ", "nu", "bra", "nịt bụng", "nit bung", "váy", "vay", "đầm", "dam", "lót nữ", "lot nu", "băng vệ sinh"]):
            gender = "FEMALE"
        elif any(w in name_lower for w in ["nam", "sịp", "sip", "bật lửa", "bat lua", "mũi khoan", "mui khoan", "xe máy", "xe may", "ô tô", "o to", "cần câu", "can cau", "mồi câu", "moi cau"]):
            gender = "MALE"
        elif any(w in name_lower for w in ["trẻ em", "tre em", "bé gái", "be gai", "bé trai", "be trai"]):
            gender = "KIDS"
        else:
            gender = "UNISEX"

        # 5. Seasonality
        if any(w in name_lower for w in ["chống nắng", "quạt", "mát", "ice silk"]):
            season = "HOT_SEASON (Nắng nóng quanh năm)"
        elif any(w in name_lower for w in ["chống thấm", "rò rỉ", "dột", "mưa", "áo mưa"]):
            season = "RAINY_SEASON (Mùa mưa cao điểm)"
        else:
            season = "ALL_YEAR (Bán quanh năm)"

        # 6. Price Fit & Impulse Calculation
        if price_lak <= 49000:
            p_range = "BUDGET (< 49k LAK)"
            price_fit_score = 0.78
            impulse_score = 0.85
            impulse_level = "HIGH"
        elif 49000 < price_lak <= 119000:
            p_range = "SWEET_SPOT (49k - 119k LAK)"
            # Optimal sweet spot centered at 89k LAK
            price_fit_score = 0.98 - abs(price_lak - 89000.0) / 300000.0
            price_fit_score = round(max(0.80, min(1.0, price_fit_score)), 2)
            impulse_score = round(0.90 + (demo_score * 0.08), 2)
            impulse_level = "HIGH"
        elif 119000 < price_lak <= 199000:
            p_range = "MID_TIER (119k - 199k LAK)"
            price_fit_score = 0.75
            impulse_score = 0.68
            impulse_level = "MEDIUM"
        else:
            p_range = "PREMIUM (> 199k LAK)"
            price_fit_score = 0.55
            impulse_score = 0.45
            impulse_level = "LOW"

        # 7. Lightweight & Shipping Score (Continuous decay)
        # Weight decay curve: 1.0 at 50g, 0.95 at 150g, 0.80 at 300g, 0.50 at 700g
        lightweight_score = round(math.exp(-max(0.0, weight_grams - 50.0) / 550.0), 2)
        lightweight_score = max(0.20, min(1.0, lightweight_score))

        if weight_grams <= 200:
            ship_diff = "EASY (Siêu nhẹ < 200g)"
        elif weight_grams <= 500:
            ship_diff = "MEDIUM (200g - 500g)"
        else:
            ship_diff = "BULKY (> 500g)"

        # 8. COD Suitability Score
        # High when price is sweet spot, size is freesize, and item is easy to inspect on delivery
        cod_score = round(0.40 * price_fit_score + 0.35 * freesize_score + 0.25 * lightweight_score, 2)
        cod_suitability = "EXCELLENT" if cod_score >= 0.80 else ("GOOD" if cod_score >= 0.60 else "POOR")

        # 9. Cross-Category Transferable Utility Score
        cross_util = round(0.45 * problem_score + 0.35 * demo_score + 0.20 * freesize_score, 2)

        return ProductDNAFeatures(
            category=category,
            product_type=name,
            price_range_lak=p_range,
            size_dependency=size_dep,
            color_dependency="LOW",
            weight_grams=weight_grams,
            shipping_difficulty=ship_diff,
            problem_solving_level=problem_level,
            visual_demo_potential=demo_level,
            impulse_buy_potential=impulse_level,
            repeat_purchase_potential=repeat_pot,
            gender_target=gender,
            seasonality=season,
            bundle_potential=bundle_pot,
            cod_suitability=cod_suitability,
            return_risk=ret_risk,
            problem_solving_score=round(problem_score, 2),
            visual_demo_score=round(demo_score, 2),
            freesize_score=round(freesize_score, 2),
            lightweight_score=round(lightweight_score, 2),
            price_fit_score=round(price_fit_score, 2),
            cod_suitability_score=round(cod_score, 2),
            impulse_buy_score=round(impulse_score, 2),
            low_return_risk_score=round(low_return_risk_score, 2),
            cross_category_utility_score=round(cross_util, 2)
        )

