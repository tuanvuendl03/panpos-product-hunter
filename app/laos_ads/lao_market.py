# -*- coding: utf-8 -*-
"""Lao market intelligence, demographics, logistics & cultural profiles."""

from typing import Dict, Any, List

# Cultural & Demographic Profiles for Laos E-Commerce
LAO_MARKET_PROFILE = {
    "primary_channels": ["Facebook (85%+ market share)", "TikTok", "WhatsApp"],
    "primary_payment_methods": ["Cash on Delivery (COD ~85%)", "BCEL One Bank Transfer (~15%)"],
    "top_provinces": [
        "Vientiane Capital (ນະຄອນຫຼວງວຽງຈັນ)",
        "Champasak / Pakse (ຈຳປາສັກ)",
        "Savannakhet (ສະຫວັນນະເຂດ)",
        "Luang Prabang (ຫຼວງພະບາງ)",
        "Khammouane / Thakhek (ຄຳມ່ວນ)"
    ],
    "cultural_nuances": [
        "Thai language comprehension: Over 85% of urban Laos understand spoken Thai.",
        "Visual demonstration: Extremely responsive to problem-solving Before/After videos.",
        "Pricing transparency: Must display prices in Lao Kip (₭ / LAK) clearly.",
        "Freesize & Elasticity: Strong preference for freesize/stretch items to eliminate return risk."
    ]
}


def get_lao_ad_template_dictionary() -> Dict[str, str]:
    """Common Lao vocabulary and call-to-actions for ad copywriting."""
    return {
        "special_promo": "ໂປຣໂມຊັ່ນພິເສດ",
        "free_shipping": "ສົ່ງຟຣີທົ່ວປະເທດ",
        "cod_check_before_pay": "ເກັບເງິນປາຍທາງ ກວດເຄື່ອງກ່ອນຈ່າຍ",
        "limited_stock": "ສິນຄ້າມີຈຳນວນຈຳກັດ",
        "order_now": "ສັ່ງຊື້ດຽວນີ້",
        "buy_1_get_1": "ຊື້ 1 ແຖມ 1",
        "combo_price": "ຊຸດໂປຣພິເສດ",
        "guarantee_quality": "ຮັບປະກັນຄຸນນະພາບ 100%",
        "inbox_now": "ທັກແຊັດດ່ວນເພື່ອຮັບໂປຣ"
    }
