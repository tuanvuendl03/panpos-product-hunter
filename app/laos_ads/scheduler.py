# -*- coding: utf-8 -*-
"""Daily automated product research workflow for Laos Ads Intelligence."""

from datetime import datetime
from typing import Dict, Any, Optional
from laos_ads.product_discovery import ProductDiscoveryEngine
from laos_ads.database import Database
from laos_ads.reports import ReportGenerator


class DailyResearchWorkflow:
    def __init__(self):
        self.discovery_engine = ProductDiscoveryEngine()
        self.db = Database()

    def run_daily_research(self, count: int = 50, category: Optional[str] = None) -> Dict[str, Any]:
        """Execute full daily research pipeline: discover, score, rank, store in SQLite, generate reports."""
        run_date = datetime.now().strftime("%Y-%m-%d")
        print(f"[*] Bắt đầu quy trình Daily Research cho thị trường Lào ngày {run_date}...")

        # 1. Discover and score products
        products = self.discovery_engine.discover_products(category=category, count=count)
        print(f"[*] Đã thu thập và chấm điểm {len(products)} sản phẩm tiềm năng.")

        # 2. Save all to database
        saved_ids = []
        for p in products:
            pid = self.db.save_product(p)
            saved_ids.append(pid)

        # 3. Generate Reports
        report_files = ReportGenerator.generate_daily_report(products, run_date=run_date)
        print(f"[+] Báo cáo Markdown: {report_files['markdown']}")
        print(f"[+] Dữ liệu JSON: {report_files['json']}")

        # 4. Record Run History
        self.db.record_research_run(
            run_type="daily",
            category_filter=category or "all",
            products_analyzed=len(products),
            top_count=len(products),
            md_path=report_files['markdown'],
            json_path=report_files['json']
        )

        return {
            "status": "success",
            "date": run_date,
            "total_products": len(products),
            "reports": report_files,
            "top_products": [p.to_dict() for p in products[:5]]
        }
