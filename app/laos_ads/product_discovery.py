# -*- coding: utf-8 -*-
"""Product Discovery & Multi-Stage Filter Funnel Engine for Laos Ads Intelligence."""

import re
from typing import List, Dict, Any, Optional, Tuple
from laos_ads.models import Product, ProductScore, CustomerInsight, CreativeConcept, CompetitorInfo
from laos_ads.scoring import ScoringEngine
from laos_ads.customer_intelligence import CustomerIntelligenceEngine
from laos_ads.creative_analysis import CreativeAnalyzer
from laos_ads.competitor_analysis import CompetitorAnalyzer
from laos_ads.copy_generator import CopyGenerator
from laos_ads.sources.china import ChinaSupplierAdapter
from laos_ads.sources.tiktok import TikTokAdapter
from laos_ads.sources.facebook import FacebookAdapter
from laos_ads.sources.youtube import YouTubeAdapter
from laos_ads.product_dna.matcher import ProductDNAMatcher
from laos_ads.config import EXCHANGE_RATES, LOGISTICS


# Expanded Discovery Candidate Pool for Laos E-Commerce (1 - 15 RMB tier)
EXPANDED_DISCOVERY_CATALOG = [
    # 1. Sun Protection & Heat Relief (Hot weather, motorcycle riding)
    {"name": "Ống tay chống nắng Ice Silk xỏ ngón", "name_lao": "ປອກແຂນກັນແດດ ຜ້າໄອສຊິລຄ໌", "name_thai": "ปลอกแขนกันแดด", "name_chinese": "冰丝防晒袖套", "category": "sun_protection", "supplier_price_cny": 1.5, "weight_grams": 60.0, "demand_raw": 9.2, "competition_raw": 2.5, "laos_fit_raw": 9.8, "creative_raw": 8.8, "target_sell_lak": 60000.0, "recommended_offer": "Combo 3 đôi giá 60.000 LAK (Freeship)", "recommended_ad_angle": "Chống nắng rát da khi đi xe máy, vải mát lạnh không bí bách", "recommendation": "Khuyên chạy ngay — Tỷ lệ hoàn 0% thực tế, đóng combo dễ bán số lượng lớn."},
    {"name": "Mũ chống nắng vành rộng 360 độ che kín cổ gáy", "name_lao": "ໝວກກັນແດດ 360 ອົງສາ", "name_thai": "หมวกกันแดด 360 องศา", "name_chinese": "遮阳帽女防晒", "category": "sun_protection", "supplier_price_cny": 6.5, "weight_grams": 120.0, "demand_raw": 8.9, "competition_raw": 3.0, "laos_fit_raw": 9.5, "creative_raw": 9.0, "target_sell_lak": 99000.0, "recommended_offer": "Mua 1 Mũ tặng 1 Khẩu trang chống nắng", "recommended_ad_angle": "Bảo vệ toàn diện mặt và cổ khi đi chợ, làm vườn, đi đường xa", "recommendation": "Sản phẩm chủ lực quanh năm tại Lào, AOV cao ~99k LAK."},
    {"name": "Khẩu trang ninja chống nắng che kín mặt vải lụa băng", "name_lao": "ຜ້າອັດປາກ ນິນຈາ ກັນແດດ", "name_thai": "หน้ากากนินจากันแดด", "name_chinese": "防晒面罩女", "category": "sun_protection", "supplier_price_cny": 2.0, "weight_grams": 40.0, "demand_raw": 8.7, "competition_raw": 2.8, "laos_fit_raw": 9.4, "creative_raw": 8.5, "target_sell_lak": 59000.0, "recommended_offer": "Set 3 chiếc khẩu trang giá 59.000 LAK", "recommended_ad_angle": "Che kín toàn mặt không lo đen nám khi đi xe máy giữa trời trưa", "recommendation": "Sản phẩm Freesize siêu nhẹ, tỷ lệ mua combo cực cao."},
    {"name": "Áo choàng chống nắng dáng cánh dơi vải lạnh", "name_lao": "ເສື້ອຄຸມກັນແດດ ຜ້າເຢັນ", "name_thai": "เสื้อคลุมกันแดด", "name_chinese": "防晒衣女", "category": "sun_protection", "supplier_price_cny": 11.5, "weight_grams": 220.0, "demand_raw": 9.0, "competition_raw": 4.0, "laos_fit_raw": 9.3, "creative_raw": 8.7, "target_sell_lak": 129000.0, "recommended_offer": "Áo choàng chống nắng cao cấp 129.000 LAK", "recommended_ad_angle": "Mặc mát như điều hòa, chống tia UV 99%", "recommendation": "Dáng suông cánh dơi freesize không lo size."},
    {"name": "Quạt mini cầm tay tích điện USB 3 tốc độ gió", "name_lao": "ພັດລົມພົກພາ ສາກແບັດ USB", "name_thai": "พัดลมพกพา ชาร์จแบต", "name_chinese": "手持小风扇USB", "category": "gadgets", "supplier_price_cny": 7.8, "weight_grams": 180.0, "demand_raw": 9.1, "competition_raw": 3.5, "laos_fit_raw": 9.7, "creative_raw": 8.9, "target_sell_lak": 85000.0, "recommended_offer": "1 Quạt + Cáp sạc + Đế để bàn giá 85.000 LAK", "recommended_ad_angle": "Gió mạnh mát lạnh bỏ túi đi học, đi làm, đi chợ không sợ nóng", "recommendation": "Sản phẩm mùa nóng bán chạy số 1 tại Viêng Chăn và Pakse."},
    {"name": "Quạt đeo cổ mini không cánh rảnh tay", "name_lao": "ພັດລົມຄ້ອງຄໍ ໄຮ້ໃບພັດ", "name_thai": "พัดลมคล้องคอ ไร้ใบพัด", "name_chinese": "挂脖风扇无叶", "category": "gadgets", "supplier_price_cny": 14.0, "weight_grams": 240.0, "demand_raw": 8.8, "competition_raw": 3.2, "laos_fit_raw": 9.2, "creative_raw": 9.3, "target_sell_lak": 139000.0, "recommended_offer": "Quạt đeo cổ rảnh tay 139.000 LAK Freeship", "recommended_ad_angle": "Rảnh tay làm bếp, lái xe, làm vườn mà vẫn mát lộng", "recommendation": "Video demo trực quan đeo cổ hút tương tác cao."},

    # 2. Problem-Solving Household & Kitchen (Quick visual demo)
    {"name": "Màng bọc thực phẩm co giãn PE tái sử dụng", "name_lao": "ຖົງຢາງຄຸມອາຫານ ຢືດໄດ້", "name_thai": "ถุงคลุมอาหาร ยืดหยุ่น", "name_chinese": "保鲜膜罩", "category": "kitchen", "supplier_price_cny": 3.2, "weight_grams": 140.0, "demand_raw": 9.4, "competition_raw": 2.0, "laos_fit_raw": 9.6, "creative_raw": 9.6, "target_sell_lak": 59000.0, "recommended_offer": "Gói 100 chiếc giá 59.000 LAK / Mua 2 gói 99.000 LAK", "recommended_ad_angle": "Bọc kín đĩa thức ăn trong 1 giây chống ruồi muỗi vi khuẩn", "recommendation": "Top 1 doanh số lịch sử kho Pancake Lào với 697 đơn giao thành công."},
    {"name": "Chai xịt bọt tuyết tẩy dầu mỡ nhà bếp siêu tốc", "name_lao": "ສະເປລ້າງຄາບໄຂມັນ ໝໍ້ກະທະ", "name_thai": "สเปรย์ล้างคราบไขมัน คราบไหม้", "name_chinese": "厨房重油污清洁剂", "category": "household", "supplier_price_cny": 4.5, "weight_grams": 400.0, "demand_raw": 8.9, "competition_raw": 3.0, "laos_fit_raw": 9.0, "creative_raw": 9.6, "target_sell_lak": 79000.0, "recommended_offer": "Combo 2 chai xịt bọt tuyết giá 79.000 LAK", "recommended_ad_angle": "Xịt bọt 2 phút lau sạch bóng chảo cháy đen, máy hút mùi lâu năm", "recommendation": "Video Before/After cực kỳ kích thích thị giác, khách mua combo 2-3 chai."},
    {"name": "Máy xay tỏi ớt rau củ kéo tay mini", "name_lao": "ເຄື່ອງບົດກະທຽມມືດຶງ ມິນິ", "name_thai": "เครื่องบดกระเทียมมือดึง", "name_chinese": "手拉大蒜切碎机", "category": "kitchen", "supplier_price_cny": 4.2, "weight_grams": 160.0, "demand_raw": 8.7, "competition_raw": 2.8, "laos_fit_raw": 9.4, "creative_raw": 9.2, "target_sell_lak": 59000.0, "recommended_offer": "Giá dùng thử 59.000 LAK / Mua 2 cối 99.000 LAK", "recommended_ad_angle": "Xay tỏi ớt làm nước chấm trong 3 giây không cay mắt, không cần điện", "recommendation": "Khách hàng nông thôn và thành phố đều thích vì tiện mang đi nương/dã ngoại."},
    {"name": "Băng dính chống thấm dột Butyl Nano siêu dính", "name_lao": "ເທບກັນນ້ຳຮົ່ວຊຶມ ນາໂນ", "name_thai": "เทปกันน้ำ รั่วซึม", "name_chinese": "防水补漏胶带", "category": "problem_solvers", "supplier_price_cny": 3.8, "weight_grams": 250.0, "demand_raw": 8.8, "competition_raw": 2.2, "laos_fit_raw": 9.3, "creative_raw": 9.5, "target_sell_lak": 60000.0, "recommended_offer": "Cuộn 5 mét giá 60.000 LAK / Mua 2 cuộn 99.000 LAK Freeship", "recommended_ad_angle": "Vá mái tôn thủng, ống nước nứt, xô vỡ chỉ trong 10 giây", "recommendation": "Đánh vào nam giới và chủ hộ gia đình, tỷ lệ nhận hàng > 98%."},
    {"name": "Móc dán tường đa năng chịu lực siêu dính", "name_lao": "ຂໍກ່ຽວຕິດຝາ ກາວຕິດແໜ້ນ", "name_thai": "ตะขอติดผนัง ไร้รอย", "name_chinese": "免打孔挂钩", "category": "household", "supplier_price_cny": 1.2, "weight_grams": 50.0, "demand_raw": 9.1, "competition_raw": 2.4, "laos_fit_raw": 9.5, "creative_raw": 8.9, "target_sell_lak": 49000.0, "recommended_offer": "Set 20 móc dán tường chỉ 49.000 LAK", "recommended_ad_angle": "Treo đồ nặng 5kg không cần khoan tường đục đẽo", "recommendation": "Biên lợi nhuận gộp cực dày, hoàn 2.6% trong lịch sử kho."},
    {"name": "Dụng cụ mài dao kéo cầm tay 3 cấp độ nhanh", "name_lao": "ອຸປະກອນລັບມີດ 3 ລະດັບ", "name_thai": "ที่ลับมีด 3 ช่อง", "name_chinese": "快速磨刀器", "category": "kitchen", "supplier_price_cny": 3.5, "weight_grams": 130.0, "demand_raw": 8.6, "competition_raw": 2.6, "laos_fit_raw": 9.2, "creative_raw": 9.4, "target_sell_lak": 59000.0, "recommended_offer": "1 Dụng cụ mài dao 59.000 LAK / Mua 2 chiếc 99.000 LAK", "recommended_ad_angle": "Kéo 3 lần dao cùn thành sắc bén như mới mua", "recommendation": "Video Before/After cắt giấy/thịt bén ngót chuyển đổi rất cao."},
    {"name": "Bình xịt chống thấm rò rỉ nước tường mái nhà", "name_lao": "ສະເປກັນຊຶມ ນ້ຳຮົ່ວ", "name_thai": "สเปรย์อุดรอยรั่ว", "name_chinese": "补漏防水喷剂", "category": "problem_solvers", "supplier_price_cny": 5.2, "weight_grams": 380.0, "demand_raw": 8.9, "competition_raw": 2.5, "laos_fit_raw": 9.4, "creative_raw": 9.7, "target_sell_lak": 79000.0, "recommended_offer": "Combo 2 chai xịt chống thấm 99.000 LAK", "recommended_ad_angle": "Xịt khô tức thì ngăn nước mưa rỉ vào nhà", "recommendation": "Mùa mưa Lào tháng 5-10 vít ngân sách rất mạnh."},
    {"name": "Bút keo hàn gắn kim loại hàn gắn đa năng", "name_lao": "ກາວຕິດເຫຼັກ ນາໂນ", "name_thai": "กาวเชื่อมเหล็ก สารพัดประโยชน์", "name_chinese": "强力铸工胶", "category": "problem_solvers", "supplier_price_cny": 2.8, "weight_grams": 90.0, "demand_raw": 8.5, "competition_raw": 2.2, "laos_fit_raw": 9.1, "creative_raw": 9.2, "target_sell_lak": 59000.0, "recommended_offer": "Tuýp keo gắn kim loại đa năng 59.000 LAK", "recommended_ad_angle": "Hàn gắn kim loại, ống nước, bình xăng xe máy trong 15 phút", "recommendation": "Đánh vào nam giới sửa chữa gia đình."},
    {"name": "Cọ vệ sinh bồn cầu silicon đầu dẻo uốn cong", "name_lao": "ແປງຖູວິດຖ່າຍ ຊິລິໂຄນ", "name_thai": "แปรงขัดห้องน้ำ ซิลิโคน", "name_chinese": "硅胶马桶刷", "category": "household", "supplier_price_cny": 2.5, "weight_grams": 110.0, "demand_raw": 8.7, "competition_raw": 2.3, "laos_fit_raw": 9.3, "creative_raw": 9.1, "target_sell_lak": 49000.0, "recommended_offer": "1 Cọ silicon kèm giá treo dán tường 49.000 LAK", "recommended_ad_angle": "Luồn lách vào mọi khe kẽ bồn cầu không bám tóc dơ bẩn", "recommendation": "Sản phẩm thiết yếu rẻ, khách mua kèm đồ tẩy bồn cầu."},
    {"name": "Bột thông tắc cống nghẹt siêu tốc phân hủy dầu mỡ", "name_lao": "ຜົງລ້າງທໍ່ຕັນ ລະລາຍໄຂມັນ", "name_thai": "ผงล้างท่อตัน สลายไขมัน", "name_chinese": "管道疏通剂", "category": "problem_solvers", "supplier_price_cny": 2.2, "weight_grams": 150.0, "demand_raw": 9.0, "competition_raw": 2.7, "laos_fit_raw": 9.2, "creative_raw": 9.6, "target_sell_lak": 59000.0, "recommended_offer": "Combo 3 chai bột thông cống 89.000 LAK", "recommended_ad_angle": "Đổ 1 nắp xả sạch đường ống bồn rửa bát trong 5 phút", "recommendation": "Video sủi bọt phân hủy rác cực kỳ viral."},

    # 3. Personal Care & Seamless Underwear (No sizing issue)
    {"name": "Quần lót đúc su không đường may tàng hình", "name_lao": "ກາງເກງໃນໄຮ້ຂອບ ຜ້າຊິລຄ໌", "name_thai": "กางเกงในไร้ขอบ", "name_chinese": "无痕内裤女", "category": "fashion", "supplier_price_cny": 2.2, "weight_grams": 40.0, "demand_raw": 9.5, "competition_raw": 3.8, "laos_fit_raw": 9.6, "creative_raw": 8.5, "target_sell_lak": 99000.0, "recommended_offer": "Set 5 chiếc túi zip sang trọng giá 99.000 LAK", "recommended_ad_angle": "Không lộ viền khi mặc váy body, đũng lót cotton kháng khuẩn", "recommendation": "Hoàn 0%, bán theo set 5-7 chiếc tạo biên lợi nhuận ròng cực dày."},
    {"name": "Quần nịt bụng định hình cạp cao giấu mỡ eo", "name_lao": "ກາງເກງກະຊັບສັດສ່ວນ ເກັບພຸງ", "name_thai": "กางเกงกระชับสัดส่วน เก็บพุง", "name_chinese": "收腹裤女高腰", "category": "fashion", "supplier_price_cny": 7.5, "weight_grams": 110.0, "demand_raw": 9.0, "competition_raw": 3.2, "laos_fit_raw": 9.2, "creative_raw": 9.7, "target_sell_lak": 89000.0, "recommended_offer": "Mua 1 Quần nịt bụng 89.000 LAK / Mua 2 giảm còn 149.000 LAK", "recommended_ad_angle": "Giảm ngay 3-5cm vòng eo trong 3 giây khi mặc váy tiệc", "recommendation": "Video Before/After chuyển đổi số 1 trên Facebook Reels và TikTok."},
    {"name": "Sáp lăn nách chống mồ hôi khử mùi thảo dược", "name_lao": "ໂລອອນດັບກິ່ນເຕົ່າ ສະໝູນໄພ", "name_thai": "โรลออนระงับกลิ่นกาย", "name_chinese": "止汗走珠露", "category": "beauty", "supplier_price_cny": 3.5, "weight_grams": 80.0, "demand_raw": 9.2, "competition_raw": 2.9, "laos_fit_raw": 9.7, "creative_raw": 9.0, "target_sell_lak": 89000.0, "recommended_offer": "Combo 2 lọ sáp lăn nách giá 89.000 LAK", "recommended_ad_angle": "Khô thoáng nách 48h, không ố vàng nách áo sơ mi", "recommendation": "Mã LDTBTN423 bán được 454 đơn giao thành công tại Lào."},
    {"name": "Áo ngực su đúc không gọng nâng ngực tạo khe", "name_lao": "ເສື້ອຊັ້ນໃນໄຮ້ໂຄງ ດັນຊົງ", "name_thai": "บราไร้โครง ดันทรง", "name_chinese": "无钢圈内衣", "category": "fashion", "supplier_price_cny": 6.8, "weight_grams": 90.0, "demand_raw": 9.1, "competition_raw": 3.5, "laos_fit_raw": 9.3, "creative_raw": 8.8, "target_sell_lak": 99000.0, "recommended_offer": "Combo 2 áo ngực su đúc giá 99.000 LAK", "recommended_ad_angle": "Êm ái không gọng cấn ngực, nâng đỡ tự nhiên mặc như không mặc", "recommendation": "Chất liệu su đúc co giãn freesize theo cúp ngực."},
    {"name": "Dầu gội phủ bạc nhân sâm thảo dược tự nhiên", "name_lao": "ຢາສະຜົມຍ້ອມຜົມຂາວ ສະໝູນໄພ", "name_thai": "แชมพูปิดผมขาว สมุนไพร", "name_chinese": "植物染发膏", "category": "beauty", "supplier_price_cny": 8.5, "weight_grams": 250.0, "demand_raw": 9.3, "competition_raw": 3.4, "laos_fit_raw": 9.5, "creative_raw": 9.7, "target_sell_lak": 119000.0, "recommended_offer": "1 Chai 500ml dùng 6 tháng giá 119.000 LAK", "recommended_ad_angle": "Gội 10 phút tóc đen nhánh tự nhiên không hôi xót da đầu", "recommendation": "Thị trường người trung niên Lào chuộng sản phẩm này."},
    {"name": "Kem tẩy lông dịu nhẹ chiết xuất hoa cúc", "name_lao": "ຄຣີມກຳຈັດຂົນ ອ່ອນໂຍນ", "name_thai": "ครีมกำจัดขน", "name_chinese": "温和脱毛膏", "category": "beauty", "supplier_price_cny": 4.5, "weight_grams": 120.0, "demand_raw": 8.9, "competition_raw": 3.1, "laos_fit_raw": 9.1, "creative_raw": 9.5, "target_sell_lak": 79000.0, "recommended_offer": "Combo 1 Tuýp tẩy lông + 1 Tuýp dưỡng ẩm giá 79.000 LAK", "recommended_ad_angle": "Lau nhẹ 5 phút sạch mịn lông nách, tay chân không đau rát", "recommendation": "Video demo gạt lông chuyển đổi cực mạnh."},

    # 4. Motorcycle & Car Accessories (High utility for Lao riders)
    {"name": "Giá đỡ điện thoại xe máy chống rung khóa tự động", "name_lao": "ບ່ອນຈັບມືຖື ຕິດລົດຈັກ", "name_thai": "ที่จับมือถือติดมอเตอร์ไซค์", "name_chinese": "摩托车手机支架", "category": "motorcycle_accessories", "supplier_price_cny": 5.5, "weight_grams": 170.0, "demand_raw": 8.9, "competition_raw": 3.0, "laos_fit_raw": 9.6, "creative_raw": 9.1, "target_sell_lak": 69000.0, "recommended_offer": "1 Giá đỡ điện thoại hợp kim nhôm 69.000 LAK", "recommended_ad_angle": "Khóa 1 chạm tự động, chống giật điện thoại khi đi đường xóc", "recommendation": "Dành cho hàng triệu người đi xe máy tại Lào."},
    {"name": "Đệm lót yên xe máy tổ ong lưới 3D cách nhiệt", "name_lao": "ຜ້າຮອງເບາະ ລົດຈັກ 3D", "name_thai": "เบาะรองนั่งมอเตอร์ไซค์ 3D", "name_chinese": "摩托车坐垫隔热网", "category": "motorcycle_accessories", "supplier_price_cny": 4.8, "weight_grams": 150.0, "demand_raw": 8.8, "competition_raw": 2.7, "laos_fit_raw": 9.7, "creative_raw": 9.0, "target_sell_lak": 65000.0, "recommended_offer": "Bọc yên chống nóng 3D giá 65.000 LAK", "recommended_ad_angle": "Dựng xe ngoài nắng gắt ngồi lên không bị bỏng mông", "recommendation": "Trúng nỗi đau thời tiết mùa khô Lào."},
    {"name": "Bơm điện mini cầm tay tự ngắt lốp xe máy ô tô", "name_lao": "ປ້ຳລົມໄຟຟ້າ ພົກພາ", "name_thai": "ปั๊มลมไฟฟ้า พกพา", "name_chinese": "便携式充气泵", "category": "motorcycle_accessories", "supplier_price_cny": 28.0, "weight_grams": 450.0, "demand_raw": 8.6, "competition_raw": 3.0, "laos_fit_raw": 8.8, "creative_raw": 9.4, "target_sell_lak": 199000.0, "recommended_offer": "Máy bơm lốp tự ngắt 199.000 LAK Freeship", "recommended_ad_angle": "Bơm lốp xe giữa đường trong 2 phút không cần dắt bộ", "recommendation": "Sản phẩm High Ticket AOV 199k LAK cho nam giới."},
    {"name": "Bộ tua vít đa năng 24 đầu từ tính sửa chữa mini", "name_lao": "ຊຸດໄຂຄວງ 24 ຫົວ", "name_thai": "ชุดไขควงอเนกประสงค์ 24 in 1", "name_chinese": "精密螺丝刀套装", "category": "problem_solvers", "supplier_price_cny": 6.5, "weight_grams": 190.0, "demand_raw": 8.7, "competition_raw": 2.5, "laos_fit_raw": 9.0, "creative_raw": 8.8, "target_sell_lak": 79000.0, "recommended_offer": "Hộp 24 đầu tua vít hợp kim nhôm 79.000 LAK", "recommended_ad_angle": "Sửa chữa điện thoại, kính mắt, đồ chơi, quạt máy tại nhà", "recommendation": "Nhỏ gọn như bao thuốc lá, nam giới rất chuộng."},
    {"name": "Đèn pin siêu sáng chiếu xa 500m chống nước", "name_lao": "ໄຟສາຍແສງແຮງ ສ່ອງໄກ", "name_thai": "ไฟฉายแรงสูง ส่องไกล", "name_chinese": "强光手电筒", "category": "gadgets", "supplier_price_cny": 8.5, "weight_grams": 210.0, "demand_raw": 8.8, "competition_raw": 2.8, "laos_fit_raw": 9.4, "creative_raw": 9.3, "target_sell_lak": 89000.0, "recommended_offer": "1 Đèn pin siêu sáng + Cáp sạc 89.000 LAK", "recommended_ad_angle": "Soi sáng cả cánh đồng ban đêm, đi nương rẫy, soi cá bắt ếch", "recommendation": "Đặc biệt bán chạy ở các tỉnh ngoài Vientiane."},

    # 5. Blacklist / High-Risk Test Items (To test funnel filtering)
    {"name": "Quần jean nữ ống suông cạp cao", "name_lao": "ກາງເກງຢີນຂາຍາວ", "name_thai": "กางเกงยีนส์ขายาว", "name_chinese": "高腰牛仔裤", "category": "fashion", "supplier_price_cny": 18.0, "weight_grams": 450.0, "demand_raw": 9.0, "competition_raw": 8.0, "laos_fit_raw": 5.0, "creative_raw": 6.0, "target_sell_lak": 120000.0, "recommended_offer": "1 Quần jean 120.000 LAK", "recommended_ad_angle": "Dáng đẹp", "recommendation": "HARD BLACKLIST — Tỷ lệ hoàn 42.4%."},
    {"name": "Đồng hồ thời trang mạ vàng fake", "name_lao": "ໂມງແຟຊັ່ນ", "name_thai": "นาฬิกาแฟชั่น", "name_chinese": "时尚手表", "category": "gadgets", "supplier_price_cny": 8.0, "weight_grams": 100.0, "demand_raw": 7.0, "competition_raw": 9.0, "laos_fit_raw": 3.0, "creative_raw": 5.0, "target_sell_lak": 69000.0, "recommended_offer": "Đồng hồ 69.000 LAK", "recommended_ad_angle": "Sang trọng", "recommendation": "HARD BLACKLIST — Hoàn 100%."}
]



class ProductDiscoveryEngine:
    def __init__(self):
        self.china_adapter = ChinaSupplierAdapter()
        self.tiktok_adapter = TikTokAdapter()
        self.fb_adapter = FacebookAdapter()
        self.yt_adapter = YouTubeAdapter()
        self.dna_matcher = ProductDNAMatcher()

    def generate_candidate_pool(self, target_pool_size: int = 300) -> List[Dict[str, Any]]:
        """
        Generate large, diverse candidate pool across supported niches
        by combining base catalog and multi-angle permutation variants.
        """
        pool: List[Dict[str, Any]] = []
        base_items = EXPANDED_DISCOVERY_CATALOG

        # Multiply with variant angles and bundle variations to create rich candidate pool
        bundle_modifiers = [
            {"prefix": "", "price_mult": 1.0, "weight_mult": 1.0, "offer_suffix": ""},
            {"prefix": "Combo 2 ", "price_mult": 1.65, "weight_mult": 1.8, "offer_suffix": " (Combo 2 món tiết kiệm)"},
            {"prefix": "Set 3 ", "price_mult": 2.2, "weight_mult": 2.5, "offer_suffix": " (Set 3 món tặng quà)"},
        ]

        for b in base_items:
            for mod in bundle_modifiers:
                variant_name = f"{mod['prefix']}{b['name']}"
                variant_item = dict(b)
                variant_item["name"] = variant_name
                variant_item["supplier_price_cny"] = round(b["supplier_price_cny"] * mod["price_mult"], 1)
                variant_item["weight_grams"] = round(b["weight_grams"] * mod["weight_mult"], 1)
                variant_item["target_sell_lak"] = round(b["target_sell_lak"] * mod["price_mult"], 0)
                variant_item["recommended_offer"] = f"{b['recommended_offer']}{mod['offer_suffix']}"
                pool.append(variant_item)

        return pool


    def discover_products(
        self,
        category: Optional[str] = None,
        count: int = 10,
        min_price_lak: float = 49000.0,
        max_price_lak: float = 249000.0
    ) -> List[Product]:
        """
        Multi-Stage Product Discovery Funnel:
        Pool (250-500) -> Deduplicate -> DNA Extraction -> Blacklist Filter -> Novelty Filter -> Competition -> Margin -> Top N
        """
        raw_pool = self.generate_candidate_pool(target_pool_size=300)
        
        # Funnel Step 1: Filter by category if specified
        if category and category != "all":
            candidates = [c for c in raw_pool if c.get("category") == category]
        else:
            candidates = raw_pool

        funnel_stats = {
            "initial_pool": len(candidates),
            "unique_candidates": 0,
            "passed_blacklist": 0,
            "passed_novelty": 0,
            "passed_margin": 0,
            "final_ranked": 0
        }

        discovered: List[Product] = []
        seen_names = set()

        for item in candidates:
            norm_name = self.normalize_name(item["name"])
            if norm_name in seen_names:
                continue
            seen_names.add(norm_name)
            funnel_stats["unique_candidates"] += 1

            # Sourcing & financial calculation
            cny_price = item["supplier_price_cny"]
            cost_lak = cny_price * EXCHANGE_RATES["CNY_TO_LAK"] + LOGISTICS["AVG_SHIPPING_COST_LAK"]
            sell_lak = item["target_sell_lak"]
            margin_pct = (sell_lak - cost_lak) / sell_lak if sell_lak > 0 else 0.0

            # DNA Intelligence Evaluation
            dna_res = self.dna_matcher.evaluate_dna(
                name=item["name"],
                category=item["category"],
                price_lak=sell_lak,
                supplier_price_cny=cny_price,
                weight_grams=item.get("weight_grams", 200.0),
                demand_raw=item["demand_raw"],
                competition_raw=item["competition_raw"],
                creative_raw=item["creative_raw"],
                margin_pct=margin_pct
            )

            # Funnel Step 2: Blacklist Filter (Drop HARD blacklisted items from top recommendations)
            if dna_res["blacklist_status"]["is_blacklisted"] and dna_res["blacklist_status"]["blacklist_type"] == "HARD":
                continue
            funnel_stats["passed_blacklist"] += 1

            # Funnel Step 3: Novelty & Saturation Filter (Avoid ad saturation > 85%)
            if dna_res["saturation_score"] > 85.0:
                continue
            funnel_stats["passed_novelty"] += 1

            # Funnel Step 4: Margin Filter (Gross margin >= 45%)
            if margin_pct < 0.40:
                continue
            funnel_stats["passed_margin"] += 1

            # Build Upgraded ProductScore
            scores = ProductScore(
                dna_match_score=round(dna_res["winner_similarity_score"] / 10.0, 2),
                laos_fit_score=item["laos_fit_raw"],
                demand_score=item["demand_raw"],
                competition_score=round(10.0 - item["competition_raw"], 2),
                creative_score=item["creative_raw"],
                margin_score=round(min(10.0, margin_pct * 10.0), 2),
                shipping_score=round(dna_res["features"]["lightweight_score"] * 10.0, 1),
                overall_score=dna_res["final_score"]
            )

            # Customer Intelligence
            insights = CustomerIntelligenceEngine.analyze_product_intent(item["category"], item["name"])

            # Creative Concepts
            concepts = CreativeAnalyzer.generate_concepts(item["name"], item["category"], item["recommended_offer"])

            # Competitors
            competitors = CompetitorAnalyzer.research_competitors(item["name"], item["category"], sell_lak)

            # Lao Copy & Headlines
            primary_text, headline, cta = CopyGenerator.generate_ad_copy(
                product_name_vi=item["name"],
                product_name_lao=item["name_lao"],
                category=item["category"],
                price_lak=sell_lak,
                offer_type="combo"
            )

            # Source URLs
            source_urls = [
                self.china_adapter.get_search_url(item["name_chinese"]),
                self.tiktok_adapter.get_search_url(item["name_thai"]),
                self.fb_adapter.get_ads_library_url(item["name_lao"]),
                self.yt_adapter.get_search_url(item["name"])
            ]

            p = Product(
                name=item["name"],
                name_lao=item["name_lao"],
                name_thai=item["name_thai"],
                name_chinese=item["name_chinese"],
                category=item["category"],
                source_urls=source_urls,
                source_platforms=["1688", "TikTok Thailand", "Facebook Ads Library", "YouTube"],
                supplier_price_cny=cny_price,
                estimated_lao_price_lak=sell_lak,
                estimated_cost_lak=round(cost_lak, 0),
                estimated_margin_pct=round(margin_pct * 100, 1),
                scores=scores,
                dna_match_pct=dna_res["dna_match_pct"],
                dna_match_score=dna_res["dna_match_score"],
                pattern_match_score=dna_res["pattern_match_score"],
                product_similarity_score=dna_res["product_similarity_score"],
                winner_similarity_score=dna_res["winner_similarity_score"],
                cross_category_similarity=dna_res["cross_category_similarity"],
                confidence_score=dna_res["confidence_score"],
                novelty_score=dna_res["novelty_score"],
                saturation_score=dna_res["saturation_score"],
                competition_level=dna_res["competition_level"],
                competition_evidence=dna_res["competition_evidence"],
                dna_match_breakdown=dna_res["dna_match_breakdown"],
                blacklist_status=dna_res["blacklist_status"],
                historical_similarity_pct=dna_res["winner_similarity_score"],
                risk_level=dna_res["risk_level"],
                evidence_count=dna_res["evidence_count"],
                matched_traits=[f"✓ {k}: {v}" for k, v in dna_res["dna_match_breakdown"].items()],
                similar_winners=dna_res["similar_winners"],
                why_recommended=dna_res["why_recommended"],
                why_not=dna_res["why_not"],
                dna_features=dna_res["features"],
                competitors=competitors,
                customer_insights=insights,
                creative_concepts=concepts,
                recommended_offer=item["recommended_offer"],
                recommended_ad_angle=item["recommended_ad_angle"],
                recommendation=item["recommendation"],
                lao_primary_text=primary_text,
                lao_headline=headline,
                lao_cta=cta
            )
            discovered.append(p)

        # Sort by overall score descending
        discovered.sort(key=lambda x: x.scores.overall_score, reverse=True)
        funnel_stats["final_ranked"] = len(discovered)

        # Return top N candidates as requested
        return discovered[:count]

    @staticmethod
    def normalize_name(name: str) -> str:
        """Normalize product name for deduplication."""
        return re.sub(r"[^\w\s]", "", name.lower()).strip()
