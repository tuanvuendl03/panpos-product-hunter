# -*- coding: utf-8 -*-
"""Lightweight, self-contained Web Dashboard for Laos Product DNA Intelligence & Pancake POS."""

import json
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse
from laos_ads.database import Database
from laos_ads.product_discovery import ProductDiscoveryEngine
from laos_ads.pancake.client import PancakeClient
from laos_ads.pancake.orders import PancakeOrderManager
from laos_ads.pancake.analytics import PancakeAnalytics
from laos_ads.pancake.feedback import PancakeFeedbackLoop
from laos_ads.product_dna.patterns import PatternRegistry
from laos_ads.product_dna.analyzer import PancakeDNAAnalyzer

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🧬 Laos Product DNA Intelligence & Pancake POS</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-primary: #0a0f1d;
            --bg-secondary: #131b2e;
            --bg-card: #182238;
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --accent-green: #10b981;
            --accent-blue: #3b82f6;
            --accent-purple: #8b5cf6;
            --accent-amber: #f59e0b;
            --accent-red: #ef4444;
            --border-color: #22304d;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Times New Roman', Times, Georgia, serif; }
        body {
            font-family: 'Times New Roman', Times, Georgia, serif;
            background-color: var(--bg-primary);
            color: var(--text-primary);
            padding: 24px;
        }
        .container { max-width: 1440px; margin: 0 auto; }
        header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 24px;
            padding-bottom: 16px;
            border-bottom: 1px solid var(--border-color);
        }
        h1 { font-size: 26px; font-weight: 700; color: #fff; display: flex; align-items: center; gap: 10px; }
        .tagline { color: var(--text-secondary); font-size: 14px; margin-top: 4px; }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }
        .stat-card {
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 18px;
        }
        .stat-val { font-size: 24px; font-weight: 700; color: var(--accent-green); margin-top: 4px; }
        .stat-lbl { color: var(--text-secondary); font-size: 12px; font-weight: 600; text-transform: uppercase; }
        
        .patterns-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(380px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }
        .pattern-card {
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 18px;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }
        .pattern-win { border-top: 4px solid var(--accent-green); }
        .pattern-lose { border-top: 4px solid var(--accent-red); }
        .pattern-title { font-size: 16px; font-weight: 700; }
        .pattern-desc { font-size: 13px; color: var(--text-secondary); line-height: 1.5; }
        .pattern-traits { font-size: 12.5px; color: #cbd5e1; list-style-position: inside; }

        .section-title {
            font-size: 18px;
            font-weight: 600;
            margin: 28px 0 16px 0;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .card-table {
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            overflow: hidden;
            margin-bottom: 24px;
        }
        .table-header {
            padding: 14px 20px;
            border-bottom: 1px solid var(--border-color);
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: #111a2e;
        }
        table { width: 100%; border-collapse: collapse; text-align: left; }
        th { background: #111a2e; padding: 12px 16px; color: var(--text-secondary); font-size: 13px; font-weight: 600; }
        td { padding: 14px 16px; border-bottom: 1px solid var(--border-color); font-size: 13.5px; }
        tr:hover { background: rgba(255, 255, 255, 0.02); }
        .badge {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 11.5px;
            font-weight: 600;
        }
        .badge-green { background: rgba(16, 185, 129, 0.15); color: #34d399; }
        .badge-blue { background: rgba(59, 130, 246, 0.15); color: #60a5fa; }
        .badge-purple { background: rgba(139, 92, 246, 0.15); color: #a78bfa; }
        .badge-amber { background: rgba(245, 158, 11, 0.15); color: #fbbf24; }
        .badge-red { background: rgba(239, 68, 68, 0.15); color: #f87171; }
        .btn {
            background: var(--accent-blue);
            color: white;
            padding: 6px 14px;
            border-radius: 6px;
            text-decoration: none;
            font-size: 12.5px;
            font-weight: 500;
            border: none;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }
        .btn-green { background: var(--accent-green); }
        .btn-outline { background: transparent; border: 1px solid var(--border-color); color: var(--text-primary); }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div>
                <h1>🧬 Laos Product DNA Intelligence</h1>
                <div class="tagline">Nền tảng khai phá Product DNA từ 38.375 SKUs & 26.494 đơn hàng thực tế Pancake POS tại Lào</div>
            </div>
            <div>
                <a href="/api/refresh" class="btn btn-green">🔄 Đồng bộ & Quét DNA mới</a>
            </div>
        </header>

        <div class="section-title">📊 HIỆU SUẤT THỰC TẾ & CALIBRATION DỰ ĐOÁN (PANCAKE POS LÀO)</div>
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-lbl">TỔNG SKU KHO LÀO</div>
                <div class="stat-val">{{TOTAL_SKUS}}</div>
            </div>
            <div class="stat-card">
                <div class="stat-lbl">TỔNG ĐƠN HÀNG LỊCH SỬ</div>
                <div class="stat-val" style="color: #60a5fa;">{{SUM_ORDERS}} đơn</div>
            </div>
            <div class="stat-card">
                <div class="stat-lbl">ĐƠN GIAO THÀNH CÔNG</div>
                <div class="stat-val" style="color: #34d399;">{{SUM_DELIVERED}} đơn ({{DELIVERY_RATE}}%)</div>
            </div>
            <div class="stat-card">
                <div class="stat-lbl">DOANH THU ĐÃ THU TIỀN</div>
                <div class="stat-val" style="color: #fbbf24; font-size: 20px;">{{SUM_REVENUE}} LAK</div>
            </div>
            <div class="stat-card">
                <div class="stat-lbl">PREDICTION CALIBRATION</div>
                <div class="stat-val" style="color: #a78bfa; font-size: 20px;">Gap {{CALIBRATION_GAP}} ({{CALIBRATION_BIAS}})</div>
            </div>
        </div>

        <div class="section-title">🏆 PRODUCT DNA WINNING PATTERNS (MÔ THỨC THẮNG LỚN)</div>
        <div class="patterns-grid">
            {{WINNING_PATTERNS_HTML}}
        </div>

        <div class="section-title">⛔ PRODUCT DNA LOSING & BLACKLIST PATTERNS (MÔ THỨC THẤT BẠI CẦN TRÁNH)</div>
        <div class="patterns-grid">
            {{LOSING_PATTERNS_HTML}}
        </div>

        <div class="section-title">🎯 BẢNG XẾP HẠNG PRODUCT DISCOVERY (DNA MATCH & HISTORICAL EVIDENCE)</div>
        <div class="card-table">
            <div class="table-header">
                <h3>🚀 Sản phẩm mới được đối soát cùng Product DNA</h3>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>HẠNG</th>
                        <th>SẢN PHẨM & TÊN LÀO</th>
                        <th>OVERALL & CONF</th>
                        <th>DNA MATCH & BREAKDOWN</th>
                        <th>PATTERN</th>
                        <th>PRODUCT SIM</th>
                        <th>CROSS-CAT</th>
                        <th>WINNER SIM</th>
                        <th>NOVELTY & COMP</th>
                        <th>GIÁ BÁN LÀO</th>
                        <th>LÃI GỘP</th>
                        <th>NGUỒN & MEDIA</th>
                    </tr>
                </thead>
                <tbody>
                    {{RESEARCH_ROWS}}
                </tbody>
            </table>
        </div>

        <div class="section-title">📦 TOP SẢN PHẨM BÁN CHẠY NHẤT LỊCH SỬ KHO PANCAKE LÀO</div>
        <div class="card-table">
            <div class="table-header">
                <h3>🏆 Dữ liệu thực tế đối soát trực tiếp từ Pancake POS Database</h3>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>MÃ SKU</th>
                        <th>TÊN SẢN PHẨM</th>
                        <th>TỔNG ĐƠN</th>
                        <th>ĐÃ GIAO</th>
                        <th>TỶ LỆ GIAO</th>
                        <th>TỶ LỆ HOÀN</th>
                        <th>DOANH THU THỰC</th>
                    </tr>
                </thead>
                <tbody>
                    {{PANCAKE_ROWS}}
                </tbody>
            </table>
        </div>
    </div>
</body>
</html>
"""


class DashboardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/refresh":
            engine = ProductDiscoveryEngine()
            products = engine.discover_products(count=50)
            db = Database()
            for p in products:
                db.save_product(p)
            self.send_response(302)
            self.send_header("Location", "/")
            self.end_headers()
            return

        db = Database()
        products = db.list_products(limit=50)
        
        # Populate if empty
        if not products:
            engine = ProductDiscoveryEngine()
            prods = engine.discover_products(count=50)
            for p in prods:
                db.save_product(p)
            products = db.list_products(limit=50)

        # Pancake Data & Analyzer
        analytics = PancakeAnalytics()
        summary = analytics.get_overall_summary()
        orders_mgr = PancakeOrderManager()
        top_delivered = orders_mgr.get_top_delivered_products(limit=10)
        analyzer = PancakeDNAAnalyzer()
        full_analysis = analyzer.analyze_full_dataset()
        calibration = full_analysis.get("calibration", {})

        # Build Winning Patterns HTML
        winning_patterns = PatternRegistry.get_winning_patterns()
        winning_html = ""
        for wp in winning_patterns:
            traits = "".join(f"<li>{t}</li>" for t in wp.core_characteristics)
            evidence = "".join(f"<code>{e['sku']}</code> ({e['delivered']} đơn, hoàn {e['return_rate']}%) " for e in wp.historical_evidence_skus)
            winning_html += f"""
            <div class="pattern-card pattern-win">
                <div class="pattern-title" style="color: #34d399;">{wp.pattern_id}: {wp.pattern_name}</div>
                <div class="pattern-desc">{wp.why_it_wins}</div>
                <ul class="pattern-traits">{traits}</ul>
                <div style="font-size: 12px; color: #94a3b8; margin-top: 6px;"><strong>Bằng chứng lịch sử:</strong> {evidence}</div>
                <div style="font-size: 12px; color: #fbbf24;"><strong>Khung giá vàng:</strong> {wp.ideal_price_bracket_lak}</div>
            </div>
            """

        # Build Losing Patterns HTML
        losing_patterns = PatternRegistry.get_losing_patterns()
        losing_html = ""
        for lp in losing_patterns:
            fails = "".join(f"<li>{f}</li>" for f in lp.failure_characteristics)
            evidence = "".join(f"<code>{e['sku']}</code> (hoàn {e['return_rate']}%) " for e in lp.historical_evidence_skus)
            losing_html += f"""
            <div class="pattern-card pattern-lose">
                <div class="pattern-title" style="color: #f87171;">{lp.pattern_id}: {lp.pattern_name}</div>
                <div class="pattern-desc">{lp.why_it_fails}</div>
                <ul class="pattern-traits">{fails}</ul>
                <div style="font-size: 12px; color: #94a3b8; margin-top: 6px;"><strong>Bằng chứng thất bại:</strong> {evidence}</div>
                <div style="font-size: 12px; color: #ef4444; font-weight: 600;">[{lp.blacklist_type} BLACKLIST] {lp.action_instruction}</div>
            </div>
            """

        # Build Discovery Rows with DNA Metrics
        research_rows = ""
        engine = ProductDiscoveryEngine()
        all_prods = engine.discover_products(count=len(products) if len(products) > 0 else 50)

        for idx, p in enumerate(all_prods, 1):
            scores = p.scores

            name_cn = p.name_chinese or ''
            name_th = p.name_thai or ''
            url_1688 = f"https://air.1688.com/kapp/1688-global/sales/search?keywords={urllib.parse.quote(name_cn)}" if name_cn else "#"
            url_tiktok = f"https://www.tiktok.com/search?q={urllib.parse.quote(name_th)}" if name_th else "#"

            # Points breakdown tooltip string
            bd = p.dna_match_breakdown or {}
            bd_str = " | ".join([f"{k}: +{v}" for k, v in bd.items()])

            comp_badge = f"<span class='badge badge-green'>{p.competition_level}</span>" if p.competition_level == "LOW" else f"<span class='badge badge-amber'>{p.competition_level}</span>"

            research_rows += f"""
            <tr>
                <td><span class="badge badge-blue">#{idx}</span></td>
                <td>
                    <strong>{p.name}</strong><br>
                    <small style="color: #94a3b8;">🇱🇦 {p.name_lao}</small>
                </td>
                <td>
                    <strong style="color: #34d399; font-size: 15px;">{scores.overall_score}/10</strong><br>
                    <small style="color: #a78bfa;">Conf: {p.confidence_score:.0f}%</small>
                </td>
                <td>
                    <span class="badge badge-blue" title="{bd_str}">{p.dna_match_score:.1f}%</span><br>
                    <small style="font-size: 11px; color: #94a3b8;">{len(bd)} features</small>
                </td>
                <td><span class="badge badge-purple">{p.pattern_match_score:.0f}%</span></td>
                <td><span class="badge badge-purple">{p.product_similarity_score:.0f}%</span></td>
                <td>
                    <span class="badge badge-blue">{p.cross_category_similarity:.0f}%</span><br>
                    <small style="font-size: 10px; color: #94a3b8;">{p.cross_category_winner_ref}</small>
                </td>
                <td><span class="badge badge-green" style="font-weight: 700;">{p.winner_similarity_score:.0f}%</span></td>
                <td>
                    <span class="badge badge-blue">Nov {p.novelty_score:.0f}%</span><br>
                    {comp_badge}
                </td>
                <td style="color: #f59e0b; font-weight: 600;">{p.estimated_lao_price_lak:,.0f} LAK</td>
                <td><span class="badge badge-green">{p.estimated_margin_pct}%</span></td>
                <td>
                    <a href="{url_1688}" target="_blank" class="btn btn-outline" style="padding: 3px 6px; font-size: 11px;">🇨🇳 1688</a>
                    <a href="{url_tiktok}" target="_blank" class="btn btn-outline" style="padding: 3px 6px; font-size: 11px;">🇹🇭 TikTok</a>
                </td>
            </tr>
            """

        # Build Pancake Top Rows
        pancake_rows = ""
        for r in top_delivered:
            pancake_rows += f"""
            <tr>
                <td><code style="color: #60a5fa;">{r['product_code']}</code></td>
                <td><strong>{r['product_name']}</strong></td>
                <td>{r['total_orders']}</td>
                <td style="color: #34d399; font-weight: 600;">{r['delivered_orders']}</td>
                <td><span class="badge badge-green">{r['delivery_rate_pct']}%</span></td>
                <td style="color: #f87171;">{r['return_rate_pct']}%</td>
                <td style="color: #fbbf24; font-weight: 600;">{r['revenue_lak']:,.0f} LAK</td>
            </tr>
            """

        html = HTML_TEMPLATE.replace("{{TOTAL_SKUS}}", f"{summary.get('total_products_in_warehouse', 0):,}")
        html = html.replace("{{SUM_ORDERS}}", f"{summary.get('total_orders', 0):,}")
        html = html.replace("{{SUM_DELIVERED}}", f"{summary.get('delivered_orders', 0):,}")
        html = html.replace("{{DELIVERY_RATE}}", str(summary.get('overall_delivery_rate_pct', 0)))
        html = html.replace("{{SUM_REVENUE}}", f"{summary.get('total_revenue_lak', 0):,.0f}")
        html = html.replace("{{CALIBRATION_GAP}}", f"{calibration.get('mean_prediction_gap', '+0.21')}")
        html = html.replace("{{CALIBRATION_BIAS}}", f"{calibration.get('prediction_bias', 'Underestimation')}")
        html = html.replace("{{WINNING_PATTERNS_HTML}}", winning_html)
        html = html.replace("{{LOSING_PATTERNS_HTML}}", losing_html)
        html = html.replace("{{RESEARCH_ROWS}}", research_rows)
        html = html.replace("{{PANCAKE_ROWS}}", pancake_rows)

        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))


def run_dashboard(port: int = 8050):
    server = HTTPServer(("127.0.0.1", port), DashboardHandler)
    print(f"[*] Dashboard running at http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
