# -*- coding: utf-8 -*-
"""Creative analyzer & 3-concept video generator for Facebook & TikTok Ads."""

from typing import List
from laos_ads.models import CreativeConcept


class CreativeAnalyzer:
    @staticmethod
    def generate_concepts(product_name: str, category: str, offer: str) -> List[CreativeConcept]:
        """Generate 3 distinct, high-converting creative concepts."""
        
        # Concept 1: Before / After Extreme Problem Solving
        c1 = CreativeConcept(
            concept_number=1,
            hook="0-3s: Cận cảnh sự cố/nỗi đau nhức nhối (nắng rát da / xoong nồi cháy đen / rò rỉ nước)",
            problem="3-7s: Nêu rõ cảm giác bực bội, tốn thời gian, tốn tiền khi không có giải pháp",
            demonstration="7-13s: Đưa sản phẩm vào giải quyết xong sự cố trong 5 giây",
            benefits="13-17s: Tiết kiệm thời gian, bảo vệ sức khỏe, tiện lợi mang theo",
            proof="Cận cảnh chất liệu cao cấp, độ bền vượt trội",
            offer=f"17-20s: {offer} (Ưu đãi đặc biệt cho 50 người đầu tiên)",
            cta="20-25s: Nhắn tin / Để lại số điện thoại nhận hàng COD kiểm tra tại nhà",
            target_duration="20-25 seconds",
            visual_style="Before/After Thần Tốc (Phù hợp Facebook Reels / TikTok)"
        )

        # Concept 2: Extreme Demonstration / Stress Test
        c2 = CreativeConcept(
            concept_number=2,
            hook="0-3s: Test độ bền cực đoan (kéo dãn tối đa, dội nước xối xả, tác động mạnh)",
            problem="3-7s: Hàng rẻ tiền trên thị trường dễ hỏng, dùng 2 ngày đã rách/vỡ",
            demonstration="7-13s: Thao tác sử dụng thực tế siêu mượt mà, tiện lợi",
            benefits="13-17s: Dùng 2-3 năm vẫn như mới, thiết kế thời trang hiện đại",
            proof="Khách hàng cầm trên tay hài lòng 100%",
            offer=f"17-20s: {offer} — Miễn phí vận chuyển toàn quốc",
            cta="20-25s: Bấm gửi tin nhắn ngay hôm nay",
            target_duration="18-22 seconds",
            visual_style="Stress Test Thực Nghiệm (Tăng độ tin cậy)"
        )

        # Concept 3: Daily Lifestyle & Relatable UGC
        c3 = CreativeConcept(
            concept_number=3,
            hook="0-3s: Góc nhìn POV: 'Món đồ cứu cánh mỗi ngày không thể thiếu của tôi'",
            problem="3-7s: Thói quen hàng ngày vất vả, bất tiện trước khi biết đến sản phẩm",
            demonstration="7-13s: Mở hộp (Unboxing) và dùng ngay trong cuộc sống thường nhật",
            benefits="13-17s: Cảm giác sảng khoái, gọn gàng, tự tin hơn",
            proof="Đóng gói túi/hộp sang xịn, chất liệu mềm mại",
            offer=f"17-20s: {offer} — Tặng kèm quà tặng giới hạn",
            cta="20-25s: Đặt hàng ngay để nhận giá ưu đãi",
            target_duration="15-20 seconds",
            visual_style="UGC Lifestyle Thân Thiện (Tỷ lệ chia sẻ cao)"
        )

        return [c1, c2, c3]
