# -*- coding: utf-8 -*-
"""Lao customer intelligence extractor — pain points, FAQs, COD, sizing, delivery concerns."""

from typing import Dict, Any, List
from laos_ads.models import CustomerInsight


class CustomerIntelligenceEngine:
    @staticmethod
    def analyze_product_intent(category: str, product_name: str) -> CustomerInsight:
        """Extract customer intelligence tailored to Lao market consumer behavior."""
        
        # Category-specific intelligence rules
        if category in ["fashion", "sun_protection"]:
            pain_points = [
                "Nắng gắt gây rát da, đen sạm khi đi xe máy ngoài trời tại Lào",
                "Quần áo thông thường bí bách, đổ mồ hôi, dễ ố vàng",
                "Sợ mua nhầm size không vừa, khó đổi trả khi nhận hàng"
            ]
            questions = [
                "Có được kiểm tra hàng trước khi trả tiền (COD) không?",
                "Người 45kg - 65kg mặc vừa không (Freesize co giãn không)?",
                "Giao về tỉnh (Pakse, Savannakhet, Luang Prabang) mất mấy ngày?",
                "Có ship nhanh tại Viêng Chăn trong ngày không?"
            ]
            size_concerns = "Freesize co giãn 4 chiều hoặc có bảng size cân nặng rõ ràng"
            color_pref = ["Đen (ສີດຳ)", "Xám khói (ສີເທົາ)", "Hồng pastel (ສີບົວ)", "Xanh rêu (ສີຂຽວ)"]
            
        elif category in ["kitchen", "household", "problem_solvers"]:
            pain_points = [
                "Nấu ăn, làm bếp mất nhiều thời gian giã tỏi ớt, chuẩn bị gia vị",
                "Mái tôn, ống nước bị rò rỉ nước vào mùa mưa tại Lào rất khó sửa",
                "Dầu mỡ bám két đáy xoong nồi lâu ngày khó cọ rửa sạch"
            ]
            questions = [
                "Dùng có bền không, có bảo hành đổi mới nếu lỗi không?",
                "Có video hướng dẫn sử dụng thực tế không?",
                "Mua 2 món có được miễn phí vận chuyển không?"
            ]
            size_concerns = "Không áp dụng (Hàng tiêu dùng / gia dụng tiện ích)"
            color_pref = ["Trắng hiện đại", "Inox kim loại", "Xanh ngọc"]
            
        else: # gadgets, car_accessories, accessories
            pain_points = [
                "Cần tiện ích nhỏ gọn mang theo người hoặc để trên xe",
                "Tránh các loại cồng kềnh, phức tạp cần cắm điện rườm rà",
                "Muốn hàng sang xịn mịn để làm quà tặng hoặc dùng lâu dài"
            ]
            questions = [
                "Dùng pin sạc Type-C hay dùng pin tiểu?",
                "Hàng chính hãng chuẩn như hình quảng cáo không?"
            ]
            size_concerns = "Thiết kế nhỏ gọn vừa túi"
            color_pref = ["Đen mờ cao cấp", "Bạc kim loại"]

        return CustomerInsight(
            pain_points=pain_points,
            customer_questions=questions,
            price_sensitivity="Nhạy cảm với phí ship — Bán combo kèm Freeship chốt đơn nhanh nhất",
            delivery_concerns="Giao hàng tuyến Viêng Chăn 1-2 ngày, đi tỉnh 3-4 ngày",
            cod_interest="Rất cao (>90% khách hàng yêu cầu kiểm tra hàng thanh toán COD)",
            size_concerns=size_concerns,
            color_preferences=color_pref,
            quality_concerns="Cần video/ảnh chụp sản phẩm thật trước khi mua",
            trust_concerns="Chính sách cho xem hàng trước khi nhận tiền tạo niềm tin tuyệt đối",
            source="PanPos Lao Database & Lao Social Commerce Analysis"
        )
