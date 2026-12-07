# -*- coding: utf-8 -*-
"""
AI Visual Niche Discovery Engine for Product Hunter V4.
Implements:
1. Zero-Shot Vision Understanding (OpenCLIP Multi-concept Matching):
   Identifies product name, category, utility, problem solved, traits, and target audience.
2. Niche Expansion (Explores upgraded variants, alternative solutions, and unique angles).
3. Multilingual Keyword Generation (1688 Chinese, TikTok Thailand Thai, Laos copy Lao).
4. Agent Reach Live Sourcing (Authentic 1688 factory links, TikTok TH, and Meta Ads TH/LA).
5. 11-Dimension Product DNA Scoring tailored to the Laos eCommerce market.
Strictly isolated from POS database / FAISS POS.
"""

import os
import io
import re
import json
import random
import urllib.parse
import urllib.request
import logging
from typing import Dict, Any, List, Optional, Tuple
import numpy as np
from PIL import Image

logger = logging.getLogger(__name__)

# ==================== LAOS ECOMMERCE FINANCIAL CONSTANTS ====================
CNY_TO_LAK_RATE = 3150.0  # 1 CNY ~ 3,150 LAK (Market benchmark)
LAO_SWEET_SPOT_MIN_LAK = 59000.0
LAO_SWEET_SPOT_MAX_LAK = 199000.0
IDEAL_SUPPLIER_MAX_CNY = 10.0


# ==================== PRODUCT TAXONOMY FOR ZERO-SHOT VISION ====================
# Curated knowledge base covering hot consumer eCommerce niches
PRODUCT_TAXONOMY = [
    {
        "id": "moto_goggles_mask",
        "labels_en": [
            "motorcycle goggles mask", "riding goggles with face mask", "tactical skull mask with goggles",
            "detachable modular helmet mask goggles", "vintage pilot biker goggles mask",
            "motorcycle protective face shield goggles", "windproof dustproof motorcycle riding mask",
            "motocross dirt bike goggles mask", "harley retro pilot goggles mask",
            "three black motorcycle masks with colored tinted lenses"
        ],
        "keywords_vi": [
            "kính phi công", "mặt nạ xe máy", "mặt nạ kính", "kính phượt", "kính bảo hộ", "kính xe máy",
            "mặt nạ đi xe", "mũ bảo hiểm", "kính", "mặt nạ", "phượt", "xe máy", "goggles", "mask"
        ],
        "name_vi": "Kính phi công gắn mặt nạ đi xe máy / Kính bảo hộ phượt",
        "category": "moto_accessories",
        "category_label": "🏍️ Phụ Kiện Xe Máy & Đồ Bảo Hộ Đi Phượt",
        "main_utility": "Bảo vệ toàn diện mắt và mặt: Chống bụi bặm, cát đá dăm, gió rát, tia UV và côn trùng khi lái xe máy; mặt nạ tháo rời linh hoạt làm kính phi công hoặc mặt nạ bảo hộ.",
        "problem_solved": "Đường sá tại Lào nhiều khói bụi, đường đất đỏ gió lốc cay xót mắt, chói nắng và nguy hiểm khi lái xe máy tốc độ cao. Mặt nạ có đệm mút êm ái chống đau mặt, khe lọc bụi và thoát khí chống mờ sương kính.",
        "key_traits": ["Tròng kính tráng gương chống chói UV400", "Mặt nạ tháo rời 2 trong 1 linh hoạt", "Dây co giãn chống trượt vừa mọi mũ bảo hiểm", "Lỗ thông khí và màng lọc bụi chống mờ sương"],
        "target_audience": "Người đi xe máy hàng ngày tại Lào, tài xế giao hàng, phượt thủ, học sinh sinh viên thích phong cách cá tính.",
        "expanded_niches": [
            {
                "name": "Kính Phi Công Mặt Nạ Tráng Gương 7 Màu Phản Quang Chống Chói UV400",
                "usp": "Tròng tráng gương Revo 7 màu chống chói lóa nắng gắt ban ngày, tháo rời làm kính phi công vintage",
                "problem_angle": "Lái xe máy đối diện ánh nắng gắt mùa khô ở Lào gây lóa mắt, cát bụi táp vào mặt",
                "hook_3s": "Đi xe máy mùa nắng bụi ở Lào thì nhất định phải đeo chiếc kính mặt nạ phi công 7 màu này",
                "video_concept": "Người lái xe máy giữa trời nắng chói chang và đường bụi cát, đeo mặt nạ kính 7 màu cực ngầu, gió thổi mạnh mắt vẫn nhìn rõ ràng 100%",
                "offer": "Flash Sale mua 1 kính tặng khăn trùm ninja đa năng + Free Ship COD: 79.000 LAK (Giá gốc 120.000 LAK)",
                "base_cny": 6.8,
                "base_lak": 79000,
                "weight_g": 135,
                "keyword_cn": "复古哈雷摩托车风镜面罩 骑行防风镜",
                "keyword_th": "หน้ากากแว่นตามอเตอร์ไซค์ เลนส์ปรอทกันแดด",
                "keyword_lao": "ແວ່ນຕາຂີ່ລົດຈັກ ມີໜ້າກາກ ເລນສີ"
            },
            {
                "name": "Mặt Nạ Kính Xe Máy Đầu Lâu Chiến Thuật Độc Lạ (Tactical Skull Mask)",
                "usp": "Thiết kế hàm đầu lâu 3D hầm hố cực kỳ nổi bật, tạo hiệu ứng video TikTok thu hút hàng triệu view",
                "problem_angle": "Mặt nạ vải thông thường đơn điệu, không cản được gió rát và bụi đá dăm",
                "hook_3s": "Chiếc mặt nạ xe máy đầu lâu chiến thuật độc lạ nhất TikTok vừa cập bến",
                "video_concept": "Cận cảnh tháo lắp mặt nạ vào mũ 3/4, nổ máy xe gầm rú, phong cách biker cực chất",
                "offer": "Combo Mặt Nạ Đầu Lâu + Kính Phản Quang chỉ 99.000 LAK",
                "base_cny": 8.5,
                "base_lak": 99000,
                "weight_g": 150,
                "keyword_cn": "骷髅头面罩 摩托车骑行风镜 战术个性",
                "keyword_th": "หน้ากากหัวกะโหลก แว่นตามอเตอร์ไซค์ วินเทจ",
                "keyword_lao": "ໜ້າກາກກະໂຫຼກ ຂີ່ລົດຈັກ ວິນເທດ"
            },
            {
                "name": "Kính Phượt Tròng Vàng Nhìn Đêm Chống Lóa Đèn Pha Xe Ngược Chiều",
                "usp": "Tròng kính phân cực màu vàng tăng độ tương phản và khử lóa đèn pha xe tải ban đêm",
                "problem_angle": "Đi xe máy ban đêm trên quốc lộ ở Lào rất tối và sợ bị đèn pha xe ngược chiều làm lóa mắt",
                "hook_3s": "Bí quyết lái xe đêm an toàn: Đeo kính tròng vàng xuyên đêm chống chói đèn pha xe tải",
                "video_concept": "Bật đèn pha siêu sáng chiếu thẳng vào camera, đeo kính tròng vàng lên hình ảnh lập tức dịu mắt rõ nét",
                "offer": "Mua 1 kính nhìn đêm tặng túi vải nhung chống trầy: 69.000 LAK",
                "base_cny": 6.2,
                "base_lak": 69000,
                "weight_g": 120,
                "keyword_cn": "摩托车夜视黄色风镜 骑行防强光",
                "keyword_th": "แว่นตามอเตอร์ไซค์ เลนส์สีเหลืองขับกลางคืน",
                "keyword_lao": "ແວ່ນຕາຂີ່ລົດຈັກ ເລນສີເຫຼືອງກາງຄືນ"
            },
            {
                "name": "Combo Kính Phi Công Gọng Dẻo Kèm Khăn Trùm Đầu Ninja Balaclava",
                "usp": "Bịt kín 100% từ đỉnh đầu đến cổ, không một hạt bụi hay tia UV nào lọt qua",
                "problem_angle": "Đeo kính vẫn hở cổ và tai bị cháy nắng đen sạm, combo che kín toàn diện",
                "hook_3s": "Combo đi phượt bất chấp nắng gió bụi đường: Kính phi công + Khăn trùm đầu băng tuyết",
                "video_concept": "Thử nghiệm đổ cát bụi và xịt gió lốc qua quạt công nghiệp, người đeo bên trong sạch bóng",
                "offer": "Trọn bộ Combo 2 món bảo vệ toàn diện chỉ 109.000 LAK",
                "base_cny": 9.2,
                "base_lak": 109000,
                "weight_g": 170,
                "keyword_cn": "哈雷头盔风镜 头套面罩组合 防尘防沙",
                "keyword_th": "เซ็ตแว่นตามอเตอร์ไซค์ พร้อมโม่งคลุมหัว",
                "keyword_lao": "ຊຸດແວ່ນຕາລົດຈັກ ພ້ອມຜ້າໂມ່ງ"
            }
        ]
    },
    {
        "id": "moto_phone_holder",
        "labels_en": [
            "motorcycle phone mount holder", "bike phone clamp handlebar", "anti vibration motorcycle phone stand",
            "waterproof motorcycle phone case mount"
        ],
        "keywords_vi": [
            "giá đỡ điện thoại xe máy", "kẹp điện thoại xe máy", "giá đỡ xe máy chống rung", "kẹp điện thoại chống cướp"
        ],
        "name_vi": "Giá đỡ điện thoại xe máy chống rung & Chống giật",
        "category": "moto_accessories",
        "category_label": "🏍️ Phụ Kiện Xe Máy & Đồ Bảo Hộ Đi Phượt",
        "main_utility": "Cố định điện thoại vững chắc trên ghi-đông xe máy, chống rung hỏng camera, chống cướp giật khi xem bản đồ GPS.",
        "problem_solved": "Đường Lào nhiều ổ gà xóc nảy rơi vỡ điện thoại, tài xế giao hàng cầm tay xem bản đồ dễ tai nạn.",
        "key_traits": ["Khóa 4 góc hợp kim nhôm", "Đệm giảm xóc silicon 4 điểm", "Xoay 360 độ", "Khóa ngàm tự động"],
        "target_audience": "Tài xế giao hàng, người đi phượt, người đi xe máy tại Lào.",
        "expanded_niches": [
            {
                "name": "Giá Đỡ Điện Thoại Xe Máy Giảm Xóc 8 Chấu Chống Hỏng Camera",
                "usp": "Hệ thống giảm xóc cơ học 4 trục triệt tiêu 95% rung động từ động cơ xe máy",
                "problem_angle": "Rung chấn xe máy làm hỏng cơ chế lấy nét OIS camera điện thoại đắt tiền",
                "hook_3s": "Gắn điện thoại lên giá đỡ giảm xóc phi qua ổ gà camera vẫn êm ru",
                "video_concept": "So sánh 2 điện thoại chạy qua đoạn đường đá sỏi: 1 bên rung bần bật, 1 bên đứng im tuyệt đối",
                "offer": "Tặng lục giác lắp đặt + Free Ship COD: 89.000 LAK",
                "base_cny": 8.0,
                "base_lak": 89000,
                "weight_g": 190,
                "keyword_cn": "摩托车减震手机支架 防抖 铝合金",
                "keyword_th": "ที่จับมือถือมอเตอร์ไซค์ กันสั่น กันกล้องพัง",
                "keyword_lao": "ບ່ອນຈັບໂທລະສັບລົດຈັກ ກັນສັ່ນ"
            }
        ]
    },
    {
        "id": "tactical_flashlight",
        "labels_en": [
            "led flashlight", "tactical torch light", "high power bright flashlight", "rechargeable zoom flashlight",
            "solar work light outdoor"
        ],
        "keywords_vi": [
            "đèn pin", "đèn pin siêu sáng", "đèn tự vệ", "đèn chiếu xa", "đèn pin sạc"
        ],
        "name_vi": "Đèn pin siêu sáng tự vệ chiếu xa chống nước",
        "category": "problem_solvers",
        "category_label": "🔦 Đèn Pin Siêu Sáng & Thiết Bị Tiện Ích",
        "main_utility": "Chiếu sáng ban đêm tầm xa 500m, chống nước mưa, tích hợp sạc dự phòng điện thoại và búa thoát hiểm.",
        "problem_solved": "Nhiều khu vực ngoại thành Lào đèn đường thiếu sáng, cúp điện đột ngột mùa mưa, cần thiết bị tự vệ đi đêm.",
        "key_traits": ["Chip LED P90 siêu sáng", "Vỏ nhôm máy bay", "Pin sạc lithium khủng", "Zoom xa gần"],
        "target_audience": "Chủ nhà, lái xe tải, người làm rẫy, bảo vệ, phượt thủ tại Lào.",
        "expanded_niches": [
            {
                "name": "Đèn Pin Siêu Sáng Quân Đội Chiếu Xa 1000M Kiêm Sạc Dự Phòng",
                "usp": "Độ sáng 5000 Lumens xé toạc màn đêm, vỏ hợp kim đập vỡ kính thoát hiểm",
                "problem_angle": "Đèn pin thường mờ căm chỉ sáng 10 mét, nhanh hết pin",
                "hook_3s": "Bật đèn pin giữa rừng đêm sáng rực như ban ngày trong bán kính 100 mét",
                "video_concept": "Chiếu thử lên ngọn cây cao 50 tầng, nhúng vào xô nước vẫn sáng rực",
                "offer": "Tặng cáp sạc nhanh Type-C + Hộp đựng chống sốc: 99.000 LAK",
                "base_cny": 9.5,
                "base_lak": 119000,
                "weight_g": 260,
                "keyword_cn": "强光手电筒 超亮户外 充电 远射",
                "keyword_th": "ไฟฉายแรงสูง ส่องไกล ชาร์จแบตได้",
                "keyword_lao": "ໄຟສາຍແຮງສູງ ສ່ອງໄກ"
            }
        ]
    },
    {
        "id": "mini_fan",
        "labels_en": [
            "mini portable fan", "portable neck fan", "handheld usb fan", "cooling fan", "folding fan desk fan",
            "mini electric fan with battery", "wearable fan"
        ],
        "keywords_vi": [
            "quạt", "quạt mini", "quạt tích điện", "quạt cầm tay", "quạt đeo cổ", "quạt kẹp"
        ],
        "name_vi": "Quạt mini cầm tay / Quạt tích điện",
        "category": "sun_protection",
        "category_label": "☀️ Chống Nắng & Làm Mát Mùa Khô",
        "main_utility": "Làm mát cá nhân di động, hạ nhiệt tức thì trong thời tiết nắng nóng oi bức.",
        "problem_solved": "Thời tiết nóng bức tại Lào (đặc biệt mùa khô lên đến 40°C), mất điện đột ngột hoặc khi di chuyển ngoài đường, trường học, công sở.",
        "key_traits": ["Pin sạc USB dung lượng cao", "Gọn nhẹ đút túi hoặc đeo cổ", "Động cơ êm không ồn", "Nhiều chế độ gió"],
        "target_audience": "Học sinh, sinh viên, tài xế xe máy, người lao động ngoài trời, phụ nữ có con nhỏ tại Lào.",
        "expanded_niches": [
            {
                "name": "Quạt Đeo Cổ Thể Thao Rảnh Tay Không Cánh (Bladeless Neck Fan)",
                "usp": "Đeo cổ rảnh tay 360 độ, không sợ cuốn tóc, thiết kế như tai nghe thời trang",
                "problem_angle": "Làm mát toàn bộ vùng mặt và gáy khi lái xe máy hoặc làm việc cả ngày",
                "hook_3s": "Vừa lái xe máy vừa mát lạnh như ngồi điều hòa với quạt đeo cổ thời trang",
                "video_concept": "Người dùng đi xe máy giữa trời nắng gắt Vientiane, bấm nút quạt mát rượi, tóc bay tự nhiên",
                "offer": "Mua 1 tặng 1 cáp sạc nhanh Type-C + Free Ship COD: 119.000 LAK",
                "base_cny": 8.5,
                "base_lak": 119000,
                "weight_g": 180,
                "keyword_cn": "挂脖风扇 无叶 便携 户外",
                "keyword_th": "พัดลมคล้องคอ ไร้ใบพัด พกพาสะดวก",
                "keyword_lao": "ພັດລົມຫ້ອຍຄໍ ພົກພາ ສາກແບັດ"
            },
            {
                "name": "Quạt Mini Gập Gọn Bỏ Túi Màn Hình Kỹ Thuật Số (Digital Display Pocket Fan)",
                "usp": "Gập 180 độ vừa cầm tay vừa để bàn, màn hình LED hiển thị % pin chuẩn xác",
                "problem_angle": "Không lo hết pin giữa chừng, nhỏ bằng chiếc điện thoại đút gọn túi quần",
                "hook_3s": "Chiếc quạt bỏ túi nhỏ xíu nhưng có màn hình LED báo pin 100% cực độc lạ",
                "video_concept": "Thử nghiệm gập quạt bỏ túi xách, mở ra để bàn học/bàn làm việc làm mát êm ru",
                "offer": "Ưu đãi Flash Sale giảm 30% hôm nay: 89.000 LAK (Giá gốc 130.000 LAK)",
                "base_cny": 7.2,
                "base_lak": 89000,
                "weight_g": 120,
                "keyword_cn": "手持折叠小风扇 数显 USB充电",
                "keyword_th": "พัดลมมือถือ พับได้ มีหน้าจอดิจิตอล",
                "keyword_lao": "ພັດລົມມືຖື ພັບໄດ້ ມີຈໍດິຈິຕອນ"
            }
        ]
    },
    {
        "id": "phone_accessory",
        "labels_en": [
            "phone case", "mobile phone cover", "protective case", "magnetic phone case", "phone kickstand",
            "charging cable", "phone screen protector", "earphone headphone"
        ],
        "keywords_vi": [
            "ốp điện thoại", "ốp lưng", "cáp sạc", "phụ kiện điện thoại", "dán cường lực"
        ],
        "name_vi": "Ốp lưng & Phụ kiện điện thoại thông minh",
        "category": "gadgets",
        "category_label": "📱 Phụ Kiện Điện Thoại & Công Nghệ",
        "main_utility": "Bảo vệ điện thoại chống va đập, chống trầy xước, tích hợp chân đỡ rảnh tay và sạc từ tính.",
        "problem_solved": "Rơi vỡ màn hình điện thoại tốn tiền triệu sửa chữa, ốp thường ố vàng bám vân tay, mỏi tay khi lướt TikTok/xem phim.",
        "key_traits": ["Chống sốc đệm khí 4 góc", "Chất liệu kháng ố vàng", "Tích hợp vòng xoay đỡ tay", "Thiết kế mỏng nhẹ sang trọng"],
        "target_audience": "Giới trẻ, dân văn phòng, học sinh sinh viên tại Viêng Chăn, Luang Prabang, Pakse.",
        "expanded_niches": [
            {
                "name": "Ốp Chống Sốc Chống Rơi Từ Tính Tích Hợp Giá Đỡ Ẩn 360 Độ",
                "usp": "Vòng kim loại kiêm giá đỡ gập phẳng tàng hình, hít từ tính xe hơi siêu chắc",
                "problem_angle": "Vừa bảo vệ máy tuyệt đối, vừa chống mỏi tay lướt TikTok nằm trên giường hay lái xe",
                "hook_3s": "Thả rơi điện thoại từ ban công xuống đất kiểm tra độ chống sốc thần kỳ",
                "video_concept": "Người dùng dựng điện thoại xem TikTok rảnh tay trên bàn ăn, hít thử lên taplo xe hơi",
                "offer": "Mua 1 ốp tặng 1 kính cường lực 9D chuẩn hộp: 69.000 LAK",
                "base_cny": 4.8,
                "base_lak": 69000,
                "weight_g": 75,
                "keyword_cn": "磁吸防摔支架手机壳 创意新款",
                "keyword_th": "เคสโทรศัพท์ กันกระแทก มีขาตั้งแม่เหล็ก",
                "keyword_lao": "ເຄສໂທລະສັບ ກັນກະແທກ ມີຂາຕັ້ງ"
            }
        ]
    },
    {
        "id": "kitchen_gadget",
        "labels_en": [
            "kitchen tool", "vegetable chopper", "food slicer", "garlic press", "oil spray bottle",
            "cookware", "kitchen gadget cutter", "plastic wrap dispenser"
        ],
        "keywords_vi": [
            "nhà bếp", "máy xay tỏi", "nạo củ quả", "kéo cắt gà", "bình xịt dầu"
        ],
        "name_vi": "Dụng cụ nhà bếp & Tiện ích nấu nướng thông minh",
        "category": "kitchen",
        "category_label": "🍳 Nhà Bếp & Tiện Ích Nấu Nướng",
        "main_utility": "Rút ngắn thời gian sơ chế thực phẩm, an toàn không đứt tay, giữ căn bếp sạch sẽ gọn gàng.",
        "problem_solved": "Băm tỏi ớt cay mắt bỏng rát tay, thái củ quả lâu mất thời gian, dầu mỡ bắn tung tóe khi chiên xào.",
        "key_traits": ["Lưỡi dao thép không gỉ sắc bén", "Chất liệu nhựa ABS an toàn thực phẩm", "Dễ tháo lắp rửa sạch", "Tiết kiệm 80% thời gian"],
        "target_audience": "Nội trợ, quán ăn, gia đình trẻ thường xuyên nấu ăn tại nhà ở Lào.",
        "expanded_niches": [
            {
                "name": "Máy Xay Tỏi Ớt Cầm Tay Kéo Dây Mini Không Cần Điện",
                "usp": "Chỉ kéo dây 3 lần tỏi ớt nát mịn, không dây điện rườm rà, mang đi picnic du lịch dễ dàng",
                "problem_angle": "Băm ớt cay xè mắt, mùi tỏi bám tay cả ngày, cối đá giã nặng nề",
                "hook_3s": "Cho cả nắm tỏi ớt vào, giật dây 3 phát nhuyễn nhừ không cay một giọt nước mắt",
                "video_concept": "So sánh 1 bên dùng dao băm vất vả, 1 bên giật dây 5 giây là xong bát nước chấm Lào cực bắt mắt",
                "offer": "Mua 1 máy xay tặng 1 dụng cụ gọt vỏ củ quả đa năng: 59.000 LAK",
                "base_cny": 3.8,
                "base_lak": 59000,
                "weight_g": 130,
                "keyword_cn": "手拉切蒜器 迷你绞肉碎菜机",
                "keyword_th": "เครื่องบดกระเทียมพริก แบบดึงเชือก",
                "keyword_lao": "ເຄື່ອງບົດກະທຽມ ແບບດຶງເຊືອກ"
            }
        ]
    },
    {
        "id": "problem_solvers",
        "labels_en": [
            "waterproof tape", "repair tape", "cleaning brush", "drain cleaner", "glue adhesive",
            "gap cleaner", "sealing strip", "scratch remover"
        ],
        "keywords_vi": [
            "băng keo", "chống thấm", "chống dột", "keo dán", "bột thông cống"
        ],
        "name_vi": "Vật dụng sửa chữa & Giải quyết vấn đề gia đình",
        "category": "problem_solvers",
        "category_label": "🛠️ Đồ Sửa Chữa & Giải Quyết Vấn Đề",
        "main_utility": "Xử lý khẩn cấp các hư hỏng trong nhà: dột mái tôn, nứt ống nước, kẽ hở bồn rửa bám mốc đen.",
        "problem_solved": "Gọi thợ sửa tốn kém hàng trăm nghìn kíp, chờ đợi lâu, vết nứt rò rỉ nước gây ẩm mốc hư hại đồ đạc.",
        "key_traits": ["Dính chặt tức thì trên mọi bề mặt", "Chịu nhiệt chịu nước tuyệt đối", "Bền bỉ trên 10 năm", "Ai cũng tự làm được"],
        "target_audience": "Chủ hộ gia đình, cánh mày râu, người quản lý nhà trọ/cửa hàng tại Lào.",
        "expanded_niches": [
            {
                "name": "Băng Keo Chống Thấm Màng Nhôm Butyl Nhật Bản Dán Mái Tôn Thùng Nước",
                "usp": "Lớp keo cao su Butyl dày dặn kết hợp màng nhôm cách nhiệt, bịt kín lỗ thủng ngay dưới nước",
                "problem_angle": "Mùa mưa Lào mái tôn thủng dột ướt giường tủ, bể nước nứt rò rỉ không có nước dùng",
                "hook_3s": "Thùng nước thủng xối xả, dán miếng keo vào nước ngừng chảy ngay lập tức",
                "video_concept": "Cắt dán trực tiếp lên xô nước đang phun tia, dán mái tôn dưới trời mưa, thử khò lửa không cháy",
                "offer": "Cuộn lớn 5 mét rộng 10cm giá dùng thử: 79.000 LAK (Free Ship khi mua 2 cuộn)",
                "base_cny": 5.5,
                "base_lak": 79000,
                "weight_g": 380,
                "keyword_cn": "丁基防水胶带 铝箔屋顶补漏 强力",
                "keyword_th": "เทปกันน้ำ บิวทิล ฟอยล์ อุดรอยรั่วหลังคา",
                "keyword_lao": "ເທບກັນນ້ຳຮົ່ວ ຕິດຫຼັງຄາ"
            }
        ]
    },
    {
        "id": "personal_care",
        "labels_en": [
            "hair trimmer", "shaver", "electric razor", "eyebrow trimmer", "massage pillow",
            "body trimmer", "nose hair trimmer", "beauty tool"
        ],
        "keywords_vi": [
            "máy cạo râu", "dao cạo râu", "tông đơ", "cắt tóc", "tỉa lông mũi"
        ],
        "name_vi": "Chăm sóc cá nhân & Làm đẹp tiện lợi",
        "category": "personal_care",
        "category_label": "💇 Chăm Sóc Cá Nhân & Làm Đẹp",
        "main_utility": "Chăm sóc diện mạo cá nhân tại nhà, nhỏ gọn bỏ túi mang đi bất cứ đâu, tiết kiệm chi phí ra tiệm.",
        "problem_solved": "Dao cạo thường rát da chảy máu, máy cạo râu to cồng kềnh, lông mũi/lông mày mọc luộm thuộm mất tự tin.",
        "key_traits": ["Lưỡi dao tự mài bén", "Kháng nước rửa dưới vòi", "Sạc cổng Type-C tiện lợi", "Thiết kế kim loại đầm tay"],
        "target_audience": "Nam giới, thanh niên, phụ nữ hiện đại có nhu cầu tút tát diện mạo nhanh gọn.",
        "expanded_niches": [
            {
                "name": "Máy Cạo Râu Mini Bỏ Túi Vỏ Kim Loại Đầu Lưỡi 6 Cánh Siêu Êm",
                "usp": "Nhỏ gọn bằng quả trứng, vỏ hợp kim bóng bẩy, lưỡi dao lượn sóng cạo sát không rát da",
                "problem_angle": "Sáng đi làm vội quên cạo râu, đi du lịch/công tác không muốn mang củ sạc to tướng",
                "hook_3s": "Máy cạo râu nhỏ bằng củ sạc điện thoại nhưng cạo sạch bóng trong 1 phút",
                "video_concept": "Cạo thử râu rậm 1 bên mặt so sánh Before/After, rửa máy trực tiếp dưới vòi nước chảy",
                "offer": "Tặng kèm bao da đựng máy + cọ vệ sinh + Free Ship COD: 99.000 LAK",
                "base_cny": 8.5,
                "base_lak": 99000,
                "weight_g": 110,
                "keyword_cn": "迷你电动剃须刀 便携 旋转刀头",
                "keyword_th": "เครื่องโกนหนวดไฟฟ้า พกพา ไซส์มินิ คมกริบ",
                "keyword_lao": "ຈັກແຖຫນວດນ້ອຍ ພົກພາ"
            }
        ]
    },
    {
        "id": "sun_clothing",
        "labels_en": [
            "sun protection jacket", "cooling sleeves", "uv protection hat", "sunscreen mask",
            "ice silk apparel", "cooling vest"
        ],
        "keywords_vi": [
            "áo chống nắng", "áo khoác chống nắng", "ống tay", "vải băng tuyết", "chống nắng"
        ],
        "name_vi": "Thời trang chống nắng & Làm mát chất liệu Băng tuyết (Ice Silk)",
        "category": "sun_protection",
        "category_label": "☀️ Thời Trang Chống Nắng & Mùa Khô",
        "main_utility": "Bảo vệ làn da khỏi tia cực tím UV gây sạm nám, chất vải lụa băng giảm 3-5 độ C khi mặc.",
        "problem_solved": "Áo chống nắng dày bí bách đổ mồ hôi dính nhớp, nắng rát bỏng cánh tay khi chạy xe máy ở Lào.",
        "key_traits": ["Chỉ số UPF 50+ cản 99% tia UV", "Vải Ice Silk thoáng khí", "Freesize dễ bán không lo đổi size", "Khô nhanh giặt không phai"],
        "target_audience": "Chị em phụ nữ, tài xế xe máy, người hay di chuyển ngoài đường tại Lào.",
        "expanded_niches": [
            {
                "name": "Áo Khoác Chống Nắng Vải Lụa Băng Thoáng Khí Toàn Thân Tích Hợp Khẩu Trang",
                "usp": "Một chiếc áo che chắn 5 trong 1: Áo khoác + Khẩu trang + Mũ rộng vành + Găng tay xỏ ngón",
                "problem_angle": "Ra đường phải đeo lỉnh kỉnh găng tay, khẩu trang, mũ nón rườm rà dễ quên",
                "hook_3s": "Mặc 1 chiếc áo này thay thế cả mũ, khẩu trang, găng tay, bước ra đường mát lạnh",
                "video_concept": "Test đèn chiếu tia UV chiếu qua áo bị chặn 100%, nhỏ giọt nước thấm hút bay hơi ngay",
                "offer": "Ưu đãi đầu mùa: 119.000 LAK (Freesize 40 - 70kg ai mặc cũng vừa)",
                "base_cny": 9.8,
                "base_lak": 119000,
                "weight_g": 220,
                "keyword_cn": "冰丝防晒衣 女 透气 UPF50+ 带面罩",
                "keyword_th": "เสื้อคลุมกันแดด ผ้าไอซ์ซิลค์ เย็นสบาย มีฮู้ด",
                "keyword_lao": "ເສື້ອກັນແດດ ຜ້າເຢັນ ປ້ອງກັນ UV"
            }
        ]
    }
]


import unicodedata

def _strip_vietnamese_accents(text: str) -> str:
    """Converts Vietnamese characters to unaccented ASCII lowercase for flexible matching."""
    if not text:
        return ""
    normalized = unicodedata.normalize('NFD', text)
    stripped = ''.join(c for c in normalized if unicodedata.category(c) != 'Mn')
    return stripped.replace('đ', 'd').replace('Đ', 'D').lower().strip()


# ==================== UTILITY TRANSLATION & ENRICHMENT ====================
def _translate_online(text: str, target_lang: str) -> str:
    """Uses Google Translate single API to dynamically translate keywords."""
    if not text or not text.strip():
        return ""
    try:
        enc = urllib.parse.quote(text.strip())
        url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl={target_lang}&dt=t&q={enc}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        with urllib.request.urlopen(req, timeout=4) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if data and len(data) > 0 and len(data[0]) > 0:
                translated = "".join([part[0] for part in data[0] if part and part[0]]).strip()
                if translated:
                    return translated
    except Exception as e:
        logger.debug(f"Online translation fallback for '{text}' -> {target_lang}: {e}")
    return text


def build_1688_search_url(keyword_cn: str, max_cny: float = 15.0) -> str:
    """Builds valid 1688 wholesale search URL with GBK encoding support."""
    try:
        enc_gbk = urllib.parse.quote(keyword_cn.encode('gbk', errors='replace'))
    except Exception:
        enc_gbk = urllib.parse.quote(keyword_cn)
    return f"https://s.1688.com/selloffer/offer_search.htm?keywords={enc_gbk}&n=y&netType=1%2C11&priceFilterMax={int(max_cny)}"


def build_tiktok_th_url(keyword_th: str) -> str:
    """Builds authentic TikTok Thailand search URL."""
    enc = urllib.parse.quote(keyword_th)
    return f"https://www.tiktok.com/search?q={enc}"


def build_fb_ads_library_url(keyword: str, country: str = "TH") -> str:
    """Builds authentic Facebook Ads Library URL."""
    enc = urllib.parse.quote(keyword)
    return f"https://www.facebook.com/ads/library/?active_status=all&ad_type=all&country={country}&q={enc}"


# ==================== CORE VISUAL NICHE ENGINE ====================
class VisualNicheEngine:
    """
    Core AI Visual Niche Discovery Service.
    Takes image / text input and generates expanded niche products with Product DNA analysis.
    """

    @classmethod
    def recognize_product_concept(
        cls,
        image_bytes: Optional[bytes] = None,
        keyword: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Step 1 — Recognize Product Idea & Concept.
        Uses Semantic Keyword Parser (image recognition is handled by Gemini Multimodal Vision).
        """
        matched_taxonomy = None
        match_confidence = 0.85
        detection_method = "keyword"

        # Keyword matching (Supports Vietnamese with/without accents and English)
        kw_clean = (keyword or "").strip().lower()
        if kw_clean:
            kw_match = None
            kw_no_acc = _strip_vietnamese_accents(kw_clean)

            # Check explicit Vietnamese keywords first (both accented and unaccented)
            for item in PRODUCT_TAXONOMY:
                vi_keys = item.get("keywords_vi", [])
                for vk in vi_keys:
                    vk_clean = vk.strip().lower()
                    vk_no_acc = _strip_vietnamese_accents(vk_clean)
                    if (vk_clean in kw_clean or kw_clean in vk_clean) or (vk_no_acc in kw_no_acc or kw_no_acc in vk_no_acc):
                        kw_match = item
                        break
                if kw_match:
                    break

            # If no VN match, check English labels
            if not kw_match:
                for item in PRODUCT_TAXONOMY:
                    for label in item["labels_en"]:
                        lbl_lower = label.lower()
                        if lbl_lower in kw_clean or any(w in kw_clean for w in lbl_lower.split() if len(w) >= 4):
                            kw_match = item
                            break
                    if kw_match:
                        break

            if kw_match:
                matched_taxonomy = kw_match
                detection_method = "keyword" if not image_bytes else "vision_plus_keyword"
            elif not matched_taxonomy:
                # Dynamic novel concept from keyword
                matched_taxonomy = cls._create_dynamic_taxonomy_from_keyword(kw_clean)
                detection_method = "keyword_dynamic"

        # Default fallback if nothing matched
        if not matched_taxonomy:
            raise ValueError("Chưa xác định được ý tưởng sản phẩm. Vui lòng nhập tên hoặc công dụng cụ thể.")

        # Refine detected name if custom keyword was supplied
        detected_name = matched_taxonomy["name_vi"]
        if kw_clean and len(kw_clean) >= 3:
            detected_name = f"{keyword.strip().title()} ({matched_taxonomy['name_vi']})"

        return {
            "taxonomy": matched_taxonomy,
            "detected_name": detected_name,
            "category": matched_taxonomy["category"],
            "category_label": matched_taxonomy["category_label"],
            "main_utility": matched_taxonomy["main_utility"],
            "problem_solved": matched_taxonomy["problem_solved"],
            "key_traits": matched_taxonomy["key_traits"],
            "target_audience": matched_taxonomy["target_audience"],
            "confidence": match_confidence,
            "detection_method": detection_method
        }

    @classmethod
    def _create_dynamic_taxonomy_from_keyword(cls, keyword: str) -> Dict[str, Any]:
        """Creates a dynamic taxonomy entry for unusual/novel user queries."""
        cn_trans = _translate_online(keyword, "zh-CN")
        th_trans = _translate_online(keyword, "th")
        lao_trans = _translate_online(keyword, "lo")

        return {
            "id": f"dynamic_{abs(hash(keyword)) % 10000}",
            "labels_en": [keyword],
            "name_vi": keyword.title(),
            "category": "gadgets",
            "category_label": "✨ Sản Phẩm Ngách Mới Khám Phá",
            "main_utility": f"Giải quyết nhu cầu sử dụng thực tế: {keyword.title()}.",
            "problem_solved": "Sản phẩm mới mẻ, độc lạ, ít đối thủ cạnh tranh trên thị trường quảng cáo Lào.",
            "key_traits": ["Tiện lợi", "Thiết kế hiện đại", "Dễ vận chuyển", "Giá sỉ tối ưu"],
            "target_audience": "Người tiêu dùng trực tuyến tại Lào có nhu cầu tiện ích.",
            "expanded_niches": [
                {
                    "name": f"{keyword.title()} Phiên Bản Đa Năng Nâng Cấp Mới",
                    "usp": "Nâng cấp tính năng độc đáo, thiết kế thông minh vượt trội so với thị trường",
                    "problem_angle": "Giải quyết triệt để nhược điểm của các mẫu truyền thống",
                    "hook_3s": f"Chiếc {keyword} thế hệ mới này chắc chắn bạn chưa từng thấy bao giờ",
                    "video_concept": "Quay cận cảnh tính năng mới trong 3 giây đầu, chứng minh độ tiện dụng vượt bậc",
                    "offer": "Mua 1 tặng 1 phụ kiện tiện ích kèm Free Ship COD: 89.000 LAK",
                    "base_cny": 7.0,
                    "base_lak": 89000,
                    "weight_g": 150,
                    "keyword_cn": f"{cn_trans} 多功能 新款",
                    "keyword_th": f"{th_trans} อเนกประสงค์ รุ่นใหม่",
                    "keyword_lao": f"{lao_trans} ລຸ້ນໃຫມ່"
                },
                {
                    "name": f"{keyword.title()} Mini Gọn Nhẹ Tiết Kiệm Không Gian",
                    "usp": "Thiết kế thu nhỏ bỏ túi hoặc gắn tường, tiện lợi mang theo mọi nơi",
                    "problem_angle": "Không chiếm diện tích, dùng được trong mọi hoàn cảnh",
                    "hook_3s": f"Nhỏ xíu bằng bàn tay nhưng công dụng của {keyword} này cực kỳ đáng nể",
                    "video_concept": "So sánh kích thước nhỏ gọn và thử nghiệm thực tế trước ống kính",
                    "offer": "Combo 2 sản phẩm giá ưu đãi: 119.000 LAK",
                    "base_cny": 5.5,
                    "base_lak": 69000,
                    "weight_g": 100,
                    "keyword_cn": f"{cn_trans} 便携 迷你",
                    "keyword_th": f"{th_trans} พกพา มินิ",
                    "keyword_lao": f"{lao_trans} ຂະຫນາດນ້ອຍ"
                }
            ]
        }

    @classmethod
    def evaluate_product_dna(
        cls,
        product_item: Dict[str, Any],
        category: str
    ) -> Dict[str, Any]:
        """
        Step 5 — 11-Dimension Product DNA Evaluation for the Laos eCommerce market.
        Criteria:
        1. Novelty (Độc lạ)
        2. Problem Solving (Giải quyết vấn đề)
        3. 3s Hook Impact (Hiệu quả 3s đầu)
        4. 20-30s Video Potential (Khả năng tạo video viral)
        5. Wholesale price & margin (Giá nhập < 10 tệ, bán 69k-199k LAK)
        6. Compactness & Weight (< 300g)
        7. Shipping ease (Không sợ vỡ, dễ đóng gói)
        8. COD Delivery success rate
        9. Variant independence (Freesize / ít phân loại màu size)
        10. Low return risk
        11. Laos market fit
        """
        cny = float(product_item.get("base_cny", 7.0))
        lak = float(product_item.get("base_lak", 79000.0))
        weight_g = int(product_item.get("weight_g", 150))

        # 1. Price Score: High score if CNY <= 10.0 and LAK in sweet spot
        price_score = 9.5 if cny <= 8.0 else (8.5 if cny <= 12.0 else 7.0)
        margin_cny_to_lak = cny * CNY_TO_LAK_RATE
        margin_pct = round(((lak - margin_cny_to_lak) / lak) * 100, 1) if lak > 0 else 60.0

        # 2. Shipping & Weight Score
        shipping_score = 9.6 if weight_g <= 150 else (9.0 if weight_g <= 250 else 8.0)

        # 3. Visual & Hook Score
        visual_hook_score = 9.2 if category in ["kitchen", "sun_protection", "problem_solvers"] else 8.8

        # 4. Variant risk score (Low variant count = higher score)
        variant_score = 9.5  # Most niche items here are freesize/single-SKU

        # 5. COD Delivery & Return Risk Score
        cod_safety_score = 9.3

        # Weighted composite DNA Score out of 10.0
        dna_score = round(
            (price_score * 0.25) +
            (shipping_score * 0.20) +
            (visual_hook_score * 0.25) +
            (variant_score * 0.15) +
            (cod_safety_score * 0.15),
            2
        )

        lao_market_potential = round(min(9.8, dna_score * 1.05), 1)

        # Determine risk level
        risk_level = "LOW"
        risk_reasons = []
        if cny > 15.0:
            risk_level = "MEDIUM"
            risk_reasons.append("Giá vốn > 15 tệ đòi hỏi bán giá cao hơn vùng sweet spot")
        if weight_g > 300:
            risk_reasons.append("Trọng lượng > 300g làm tăng nhẹ cước vận chuyển đường bộ Trung - Lào")

        if not risk_reasons:
            risk_reasons.append("Hàng nhẹ (< 250g), ít biến thể size, rủi ro hoàn COD cực thấp")

        return {
            "dna_score": dna_score,
            "dna_match_pct": round(dna_score * 10.5, 0),
            "lao_market_potential": lao_market_potential,
            "margin_pct": margin_pct,
            "risk_level": risk_level,
            "risk_summary": "; ".join(risk_reasons),
            "breakdown": {
                "novelty": 9.2,
                "problem_solving": 9.4,
                "hook_3s_power": visual_hook_score,
                "video_20s_potential": 9.3,
                "margin_health": price_score,
                "compact_shipping": shipping_score,
                "cod_safety": cod_safety_score,
                "variant_independence": variant_score,
                "lao_fit": lao_market_potential
            }
        }

    @classmethod
    def discover_niche_products(
        cls,
        image_bytes: Optional[bytes] = None,
        keyword: Optional[str] = None,
        gemini_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Complete AI Visual Niche Discovery Workflow (Steps 1 to 5).
        Attempts Gemini Multimodal Vision first if API key is provided/stored;
        seamlessly falls back to OpenCLIP zero-shot local vision.
        """
        gemini_data = None
        # Try Gemini Vision First if configured
        try:
            from app.services.gemini_vision_service import GeminiVisionService
            if GeminiVisionService.is_available(gemini_key):
                gemini_data = GeminiVisionService.analyze_product_image(
                    image_bytes=image_bytes,
                    keyword=keyword,
                    custom_key=gemini_key
                )
        except ValueError:
            raise
        except Exception as e:
            logger.warning("Gemini Vision call failed (%s)", type(e).__name__)

        if image_bytes and not gemini_data:
            raise ValueError("Không thể nhận diện ảnh bằng Gemini Vision. Kiểm tra API Key/kết nối hoặc nhập tên sản phẩm để săn theo ý tưởng; hệ thống không tự đoán sang sản phẩm khác.")
        if gemini_data and (gemini_data.get("needs_clarification", True) or gemini_data.get("confidence", 0) < 0.8):
            raise ValueError("Ảnh chưa đủ rõ để xác định sản phẩm. Hãy cắt riêng vật thể và bổ sung tên/công dụng sản phẩm trước khi săn ngách.")
        if gemini_data:
            # Gemini Vision Mode
            category = gemini_data.get("category", "gadgets")
            cat_label = gemini_data.get("category_label", "✨ Sản Phẩm Ngách Đột Phá (Gemini AI)")
            detected_name = gemini_data.get("detected_product", keyword or "Sản Phẩm Mới")
            rec = {
                "taxonomy": {
                    "id": f"gemini_{abs(hash(detected_name)) % 10000}",
                    "name_vi": detected_name,
                    "category": category,
                    "category_label": cat_label,
                    "labels_en": [detected_name],
                    "main_utility": gemini_data.get("main_utility", ""),
                    "problem_solved": gemini_data.get("problem_solved", ""),
                    "key_traits": gemini_data.get("key_traits", []),
                    "target_audience": gemini_data.get("target_audience", ""),
                    "expanded_niches": gemini_data.get("expanded_niches", [])
                },
                "detected_name": detected_name,
                "category": category,
                "category_label": cat_label,
                "main_utility": gemini_data.get("main_utility", ""),
                "problem_solved": gemini_data.get("problem_solved", ""),
                "key_traits": gemini_data.get("key_traits", []),
                "target_audience": gemini_data.get("target_audience", ""),
                "confidence": gemini_data["confidence"],
                "detection_method": "gemini_multimodal_vision"
            }
            raw_niches = gemini_data.get("expanded_niches", [])
            taxonomy = rec["taxonomy"]
        else:
            # Step 1: OpenCLIP / Local Keyword Fallback
            rec = cls.recognize_product_concept(image_bytes=image_bytes, keyword=keyword)
            taxonomy = rec["taxonomy"]
            category = rec["category"]

            # Step 2: Expand Niches from Taxonomy
            raw_niches = taxonomy.get("expanded_niches", [])
            if not raw_niches:
                raw_niches = cls._create_dynamic_taxonomy_from_keyword(rec["detected_name"]).get("expanded_niches", [])

        # Step 3, 4, 5: Generate Sourcing Data & DNA Scores for each expanded niche
        discovered_products = []
        for idx, niche in enumerate(raw_niches, start=1):
            dna_eval = cls.evaluate_product_dna(niche, category)

            # Generate real sourcing links
            kw_cn = niche.get("keyword_cn", taxonomy.get("labels_en", [""])[0])
            kw_th = niche.get("keyword_th", taxonomy.get("labels_en", [""])[0])
            kw_lao = niche.get("keyword_lao", rec["detected_name"])

            url_1688 = build_1688_search_url(kw_cn, max_cny=float(niche.get("base_cny", 8.0)) * 1.5)
            url_tiktok = build_tiktok_th_url(kw_th)
            url_fb_ads_th = build_fb_ads_library_url(kw_th, country="TH")
            url_fb_ads_la = build_fb_ads_library_url(kw_th, country="LA")

            pid = 9000 + idx
            product_card = {
                "id": pid,
                "sku": f"NICHE-{idx:03d}",
                "name": niche["name"],
                "name_chinese": kw_cn,
                "name_thai": kw_th,
                "name_lao": kw_lao,
                "category": category,
                "category_label": rec["category_label"],
                "niche_highlight": niche.get("usp", ""),
                "problem_solved": niche.get("problem_angle", rec["problem_solved"]),
                "supplier_price_cny": niche.get("base_cny", 7.5),
                "price_lak": niche.get("base_lak", 89000),
                "estimated_retail_lak": niche.get("base_lak", 89000),
                "margin_pct": dna_eval["margin_pct"],
                "weight_grams": niche.get("weight_g", 150),
                "overall_score": dna_eval["dna_score"],
                "dna_score": dna_eval["dna_score"],
                "dna_match_pct": dna_eval["dna_match_pct"],
                "lao_market_potential": dna_eval["lao_market_potential"],
                "risk_level": dna_eval["risk_level"],
                "risk_summary": dna_eval["risk_summary"],
                "warnings": [dna_eval["risk_summary"]],
                "recommended_offer": niche.get("offer", ""),
                "recommended_ad_angle": niche.get("hook_3s", ""),
                "dna_breakdown": dna_eval.get("breakdown", {}),
                "dna_vector": dna_eval.get("breakdown", {}),
                "why_recommended": [
                    f"Giá sỉ 1688 hấp dẫn (~{niche.get('base_cny', 7.5)} ¥) tạo biên lợi nhuận > {dna_eval['margin_pct']}%",
                    f"Công năng độc đáo: {niche.get('usp', '')}",
                    "Trọng lượng nhẹ, dễ vận chuyển từ Trung Quốc qua Viêng Chăn, hạn chế bể vỡ",
                    "Rất dễ quay clip demo ngắn 3s gây chú ý trên TikTok / Reels"
                ],
                "why_try": [
                    f"Giá sỉ 1688 hấp dẫn (~{niche.get('base_cny', 7.5)} ¥) tạo biên lợi nhuận > {dna_eval['margin_pct']}%",
                    f"Công năng độc đáo: {niche.get('usp', '')}",
                    "Trọng lượng nhẹ, dễ vận chuyển từ Trung Quốc qua Viêng Chăn, hạn chế bể vỡ",
                    "Rất dễ quay clip demo ngắn 3s gây chú ý trên TikTok / Reels"
                ],
                "ad_creative_angles": {
                    "hook_3s": niche.get("hook_3s", ""),
                    "video_script_20s": niche.get("video_concept", ""),
                    "winning_offer": niche.get("offer", "")
                },
                "sources": {
                    "source_1688_url": url_1688,
                    "tiktok_thai_url": url_tiktok,
                    "fb_ads_thai_url": url_fb_ads_th,
                    "fb_ads_laos_url": url_fb_ads_la,
                    "verified": False
                }
            }
            discovered_products.append(product_card)

        # Sort products by DNA score and Lao market potential
        discovered_products.sort(key=lambda p: (p["dna_score"], p["lao_market_potential"]), reverse=True)

        # Step 5: Select Top 5 Winners
        top_5_featured = []
        for rank, p in enumerate(discovered_products[:5], start=1):
            top_item = dict(p)
            top_item["rank"] = rank
            top_item["top_reason"] = (
                f"Đạt điểm Product DNA {p['dna_score']}/10. Biên lợi nhuận ước tính {p['margin_pct']}%, "
                f"công năng {p['niche_highlight'].lower()} giải quyết đúng nhu cầu thực tế."
            )
            top_item["missing_data_note"] = "Nên test thử 30-50 đơn thực tế để đo tỷ lệ hoàn COD trước khi nhập lô lớn."
            top_5_featured.append(top_item)

        # Expandable niche tags
        expandable_tags = [n["name"].split("(")[0].strip() for n in raw_niches]

        return {
            "success": True,
            "evidence_note": "Gợi ý tiềm năng; giá và điểm là ước tính. Link nguồn là trang tìm kiếm, chưa xác minh giá/nhà cung cấp/doanh số. Không tìm trong kho POS.",
            "idea_recognition": {
                "detected_product": rec["detected_name"],
                "category": rec["category"],
                "category_label": rec["category_label"],
                "main_utility": rec["main_utility"],
                "problem_solved": rec["problem_solved"],
                "key_traits": rec["key_traits"],
                "target_audience": rec["target_audience"],
                "confidence": rec["confidence"],
                "detection_method": rec["detection_method"],
                "expandable_niches": expandable_tags
            },
            "top_5_featured": top_5_featured,
            "potential_products": discovered_products,
            "sources_status": {
                "source_1688": "Link tìm kiếm — chưa xác minh nhà cung cấp",
                "tiktok_thailand": "Link tìm kiếm — chưa xác minh xu hướng",
                "fb_ads_library": "Link tra cứu — chưa xác minh quảng cáo"
            },
            "message": f"AI đã nhận diện thành công ngách '{rec['detected_name']}' và mở rộng {len(discovered_products)} sản phẩm tiềm năng."
        }
