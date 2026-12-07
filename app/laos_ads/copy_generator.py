# -*- coding: utf-8 -*-
"""Ad Copy & Video Script Generator in Lao and Vietnamese."""

from typing import Dict, Any, Tuple
from laos_ads.models import Product


class CopyGenerator:
    @staticmethod
    def generate_ad_copy(
        product_name_vi: str,
        product_name_lao: str,
        category: str,
        price_lak: float,
        offer_type: str = "combo"
    ) -> Tuple[str, str, str]:
        """
        Generate high-converting Facebook Ads copy in Lao language:
        Returns: (primary_text, headline, cta)
        """
        formatted_price = f"{price_lak:,.0f}"
        
        # Primary Text in Lao
        primary_text = f"""🔥 {product_name_lao} — ໂປຣໂມຊັ່ນພິເສດສະເພາະມື້ນີ້! 🔥

✨ ຈຸດເດັ່ນຂອງສິນຄ້າ:
✅ ຄຸນນະພາບດີເລີດ, ໃຊ້ງານງ່າຍ, ສະດວກສະບາຍ
✅ ວັດສະດຸທົນທານ, ຮັບປະກັນຄວາມພໍໃຈ 100%
✅ ສິນຄ້ານຳເຂົ້າຄຸນນະພາບສູງ

💰 ລາຄາພິເສດ: ພຽງ {formatted_price} ກີບ (LAK)
🎁 ໂປຣໂມຊັ່ນ: ສັ່ງຊື້ 2 ອັນ ສົ່ງຟຣີທົ່ວປະເທດ!

🚚 ບໍລິການເກັບເງິນປາຍທາງ (COD):
👉 ກວດເຊັກເຄື່ອງກ່ອນຈ່າຍເງິນ ຮັບປະກັນຄວາມໝັ້ນໃຈ 100%
👉 ສົ່ງໄວຮອດບ້ານ ວຽງຈັນ ແລະ ຕ່າງແຂວງ

📩 ທັກແຊັດ (Inbox) ດຽວນີ້ ເພື່ອຮັບສິດທິພິເສດຈຳນວນຈຳກັດ!"""

        # Headline in Lao
        headline = f"⚡ {product_name_lao} | ພຽງ {formatted_price} ກີບ - ສົ່ງຟຣີ COD"

        # CTA in Lao
        cta = "ສົ່ງຂໍ້ຄວາມ (Gửi tin nhắn / Send Message)"

        return primary_text, headline, cta

    @staticmethod
    def generate_video_scripts(product_name_vi: str, product_name_lao: str, price_lak: float) -> str:
        """Generate 3 short-form video scripts (15-25s) with scene directions."""
        formatted_price = f"{price_lak:,.0f}"
        return f"""
=== KỊCH BẢN VIDEO 1: BEFORE / AFTER GIẢI PHÁP THẦN TỐC (20s) ===
- [0-3s Hook]: (Visual cận cảnh sự cố / phiền toái thường ngày) -> Text/Voice: 'ເຈົ້າຍັງເຈິບັນຫານີ້ຢູ່ບໍ່?' (Bạn vẫn gặp phiền toái này sao?)
- [3-7s Problem]: (Nhân vật lắc đầu chán nản với phương pháp cũ)
- [7-13s Demo]: (Đưa {product_name_lao} vào thao tác nhanh 3 giây -> Kết quả hoàn hảo ngay lập tức)
- [13-17s Benefit]: (Gương mặt vui vẻ, giơ ngón tay like khen ngợi)
- [17-20s Offer + CTA]: (Bảng giá {formatted_price} LAK + Freeship COD) -> 'ທັກແຊັດດ່ວນ!'

=== KỊCH BẢN VIDEO 2: TEST ĐỘ BỀN VƯỢT TRỘI (18s) ===
- [0-3s Hook]: (Hành động cực đoan: Test độ co giãn / test nước / chịu lực mạnh)
- [3-8s Demo]: (Cận cảnh đường may/chất liệu xịn, chi tiết sắc nét của sản phẩm)
- [8-14s Benefit]: (Ứng dụng thực tế tiện lợi trong đời sống)
- [14-18s Offer + CTA]: (Mua 1 Tặng 1 / Set Combo ưu đãi -> 'ກວດເຄື່ອງກ່ອນຈ່າຍ!')

=== KỊCH BẢN VIDEO 3: REVIEW / UNBOXING LIFESTYLE (15s) ===
- [0-3s Hook]: (Cầm hộp hàng mở ra reo lên thích thú)
- [3-8s Demo]: (Mặc thử / Dùng thử ngay trong sinh hoạt gia đình)
- [8-12s Benefit]: (Mềm mại, thoải mái, tiết kiệm thời gian)
- [12-15s Offer + CTA]: (Giá chỉ {formatted_price} Kíp -> 'ສັ່ງຊື້ເລີຍ!')
"""
