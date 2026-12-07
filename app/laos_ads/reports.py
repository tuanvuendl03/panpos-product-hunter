# -*- coding: utf-8 -*-
"""Daily & ad-hoc report generator in Markdown and JSON formats."""

import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any
from laos_ads.models import Product
from laos_ads.config import REPORTS_DIR
from laos_ads.copy_generator import CopyGenerator


class ReportGenerator:
    @staticmethod
    def generate_daily_report(products: List[Product], run_date: str = None) -> Dict[str, str]:
        """Generate formatted Markdown and JSON reports for Top Products."""
        if not run_date:
            run_date = datetime.now().strftime("%Y-%m-%d")

        run_folder = REPORTS_DIR / run_date
        run_folder.mkdir(parents=True, exist_ok=True)

        md_file = run_folder / f"top{len(products)}_laos_ads.md"
        json_file = run_folder / f"top{len(products)}_laos_ads.json"

        # 1. Build JSON Data
        json_data = [p.to_dict() for p in products]
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)

        # 2. Build Markdown Document
        md_content = f"""# 🇱🇦 BÁO CÁO NGHIÊN CỨU SẢN PHẨM ADS THỊ TRƯỜNG LÀO (LAOS ADS INTELLIGENCE)

*Ngày tạo báo cáo:* **{run_date}**  
*Tổng số sản phẩm phân tích:* **{len(products)} sản phẩm**  
*Tiêu chí lọc:* Nguồn hàng 1688 giá 1 - 10 Tệ, Tỷ lệ hoàn thấp (< 8%), Tiềm năng video TikTok Thái & Facebook Ads Lào.

---

## 🏆 BẢNG XẾP HẠNG TOP SẢN PHẨM TIỀM NĂNG NHẤT

| Hạng | Tên sản phẩm | Danh mục | Giá nhập 1688 | Giá bán Lào (LAK) | Lãi gộp (%) | Điểm tổng | Đánh giá & Khuyến nghị |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
"""
        for idx, p in enumerate(products, 1):
            s = p.scores
            md_content += f"| **#{idx}** | **{p.name}**<br>*(Lào: {p.name_lao})* | `{p.category}` | {p.supplier_price_cny} ¥ | **{p.estimated_lao_price_lak:,.0f} LAK** | **{p.estimated_margin_pct}%** | **{s.overall_score}/10** | {p.recommendation} |\n"

        md_content += "\n---\n\n## 🔍 CHI TIẾT TỪNG SẢN PHẨM & MEDIA / MẪU ADS LÀO\n\n"

        for idx, p in enumerate(products, 1):
            s = p.scores
            ci = p.customer_insights
            md_content += f"""### #{idx}. {p.name} (Tên tiếng Lào: {p.name_lao})
- **Điểm chi tiết:** Demand: `{s.demand_score}` | Competition: `{s.competition_score}` | Laos Fit: `{s.laos_fit_score}` | Creative: `{s.creative_score}` | Margin: `{s.margin_score}` | Overall: **{s.overall_score}/10**
- **Giá nhập 1688:** `{p.supplier_price_cny} CNY` (~{p.supplier_price_cny * 3500:,.0f} VNĐ)
- **Giá bán Ads tại Lào:** `{p.estimated_lao_price_lak:,.0f} LAK` (Biên lợi nhuận gộp: **{p.estimated_margin_pct}%**)
- **Offer đề xuất:** `{p.recommended_offer}`
- **Góc tiếp cận Ads:** `{p.recommended_ad_angle}`

#### 🔗 Nguồn hàng & Kênh Media:
- 🇨🇳 **Xưởng 1688:** [{p.name_chinese}]({p.source_urls[0] if len(p.source_urls) > 0 else '#'})
- 🇹🇭 **Video TikTok Thái:** [{p.name_thai}]({p.source_urls[1] if len(p.source_urls) > 1 else '#'})
- 🇱🇦 **Facebook Ads Library Lào:** [{p.name_lao}]({p.source_urls[2] if len(p.source_urls) > 2 else '#'})

#### 📝 Mẫu Bài Viết Quảng Cáo Facebook (Tiếng Lào):
```text
{p.lao_primary_text}
```
*Headline:* `{p.lao_headline}`  
*Nút CTA:* `{p.lao_cta}`

#### 🎬 3 Kịch Bản Video Ngắn (15 - 25s):
```text
{CopyGenerator.generate_video_scripts(p.name, p.name_lao, p.estimated_lao_price_lak)}
```

---
"""

        with open(md_file, "w", encoding="utf-8") as f:
            f.write(md_content)

        return {
            "markdown": str(md_file),
            "json": str(json_file)
        }
