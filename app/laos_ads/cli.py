# -*- coding: utf-8 -*-
"""Command-line interface for Laos Ads Intelligence."""

import argparse
import sys
import io
import json
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from laos_ads.product_discovery import ProductDiscoveryEngine
from laos_ads.database import Database
from laos_ads.reports import ReportGenerator
from laos_ads.scheduler import DailyResearchWorkflow
from laos_ads.copy_generator import CopyGenerator

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

console = Console()


def cmd_research(args):
    """Execute product research with Multi-Metric Product DNA Intelligence for Laos market."""
    workflow = DailyResearchWorkflow()
    res = workflow.run_daily_research(count=args.count, category=args.category)
    
    table = Table(title=f"🧬 LAOS PRODUCT DNA INTELLIGENCE — TOP SẢN PHẨM ADS TIỀM NĂNG ({res['date']})")
    table.add_column("Hạng", style="cyan", justify="center")
    table.add_column("Sản phẩm", style="bold white")
    table.add_column("Overall", justify="center", style="bold green")
    table.add_column("DNA Match", justify="center", style="bold cyan")
    table.add_column("Pattern", justify="center", style="blue")
    table.add_column("Winner Sim", justify="center", style="bold magenta")
    table.add_column("Cross-Cat", justify="center", style="cyan")
    table.add_column("Novelty", justify="center", style="yellow")
    table.add_column("Conf", justify="center", style="green")
    table.add_column("Rủi ro", justify="center")
    table.add_column("Giá bán (LAK)", justify="right", style="yellow")
    table.add_column("Lãi gộp", justify="right", style="green")

    for idx, p in enumerate(res["top_products"], 1):
        scores = p.get("scores", {})
        risk = p.get("risk_level", "LOW")
        risk_styled = f"[green]{risk}[/green]" if "LOW" in risk else (f"[yellow]{risk}[/yellow]" if "SOFT" in risk else f"[red]{risk}[/red]")
        table.add_row(
            f"#{idx}",
            f"{p.get('name', '')}\n[dim]{p.get('name_lao', '')}[/dim]",
            f"{scores.get('overall_score', 0)}/10",
            f"{p.get('dna_match_pct', 0)}%",
            f"{p.get('pattern_match_score', 0)}%",
            f"{p.get('winner_similarity_score', 0)}%",
            f"{p.get('cross_category_similarity', 0)}%",
            f"{p.get('novelty_score', 0)}%",
            f"{p.get('confidence_score', 0)}%",
            risk_styled,
            f"{p.get('estimated_lao_price_lak', 0):,.0f} ₭",
            f"{p.get('estimated_margin_pct', 0)}%"
        )

    console.print(table)
    console.print(f"\n[green]✅ Đã lưu báo cáo Product DNA tại:[/green] {res['reports']['markdown']}")


def cmd_product(args):
    """Deep analysis of a single product with full DNA breakdown & evidence."""
    engine = ProductDiscoveryEngine()
    products = engine.discover_products(count=50)
    matched = [p for p in products if args.query.lower() in p.name.lower() or args.query.lower() in p.name_chinese.lower()]
    
    if not matched:
        console.print(f"[red]Không tìm thấy sản phẩm phù hợp với từ khóa '{args.query}'[/red]")
        return

    p = matched[0]
    s = p.scores
    breakdown_str = " | ".join(f"{k}: [bold green]{v}[/bold green]" for k, v in p.dna_match_breakdown.items())
    
    panel_content = f"""[bold yellow]Sản phẩm:[/bold yellow] {p.name}
[bold cyan]Tên tiếng Lào:[/bold cyan] {p.name_lao}
[bold green]Giá sỉ 1688:[/bold green] {p.supplier_price_cny} ¥  |  [bold yellow]Giá bán Ads Lào:[/bold yellow] {p.estimated_lao_price_lak:,.0f} LAK  |  [bold magenta]Lãi gộp:[/bold magenta] {p.estimated_margin_pct}%

[bold blue]🧬 PRODUCT DNA METRICS & BREAKDOWN:[/bold blue]
• [bold green]Overall Score:[/bold green] {s.overall_score}/10  |  [bold]Confidence Score:[/bold] {p.confidence_score}%
• [bold cyan]DNA Match Score:[/bold cyan] {p.dna_match_pct}% (Tổng hợp đặc tính)
  └ Điểm chi tiết: {breakdown_str}
• [bold blue]Pattern Match Score:[/bold blue] {p.pattern_match_score}% (Khớp mô thức thành công)
• [bold magenta]Product SKU Similarity:[/bold magenta] {p.product_similarity_score}% (Gần nhất với SKU kho)
• [bold yellow]Winner Similarity Score:[/bold yellow] {p.winner_similarity_score}% (Khả năng nằm trong vùng thắng)
• [bold cyan]Cross-Category DNA Match:[/bold cyan] {p.cross_category_similarity}% (Thừa hưởng DNA liên ngành)
• [bold green]Novelty Score:[/bold green] {p.novelty_score}%  |  [bold red]Saturation Index:[/bold red] {p.saturation_score}%  |  [bold]Cạnh tranh:[/bold] {p.competition_level}
• [bold white]Risk Level:[/bold white] {p.risk_level}  |  [bold white]Evidence Count:[/bold white] {p.evidence_count} proofs

[bold]Bằng chứng cạnh tranh thị trường Lào:[/bold]
""" + "\n".join(f"  • {e}" for e in p.competition_evidence) + """

[bold green]✅ TẠI SAO NÊN BÁN (WHY RECOMMENDED):[/bold green]
""" + "\n".join(f"  {r}" for r in p.why_recommended) + """

[bold red]⚠️ CẢNH BÁO RỦI RO & LƯU Ý (WHY NOT):[/bold red]
""" + "\n".join(f"  {r}" for r in p.why_not) + f"""

[bold]Sản phẩm tương đồng đã thắng lớn trong kho Pancake:[/bold]
""" + "\n".join(f"  • Mã {w['sku']}: {w['name']} ({w['delivered']} đơn giao, tỉ lệ hoàn {w['return_rate']}%)" for w in p.similar_winners) + f"""

[bold green]Link Xưởng 1688:[/bold green] {p.source_urls[0] if len(p.source_urls) > 0 else 'N/A'}
[bold cyan]Link Video TikTok Thái:[/bold cyan] {p.source_urls[1] if len(p.source_urls) > 1 else 'N/A'}
"""
    console.print(Panel(panel_content, title=f"🧬 PHÂN TÍCH PRODUCT DNA CHI TIẾT: {p.name}", expand=False))
    
    console.print("\n[bold yellow]📝 Mẫu Bài Quảng Cáo Facebook Tiếng Lào:[/bold yellow]")
    console.print(Panel(p.lao_primary_text, title="Facebook Ad Copy (Lao)", expand=False))




def cmd_dashboard(args):
    """Launch lightweight web dashboard."""
    from laos_ads.dashboard.app import run_dashboard
    console.print(f"[bold green]🚀 Đang khởi chạy Laos Ads Intelligence Dashboard tại http://127.0.0.1:{args.port}[/bold green]")
    run_dashboard(port=args.port)


def cmd_backtest(args):
    """Run scientific out-of-sample backtest against Pancake POS historical dataset."""
    from laos_ads.backtest.engine import BacktestEngine
    console.print(f"[bold cyan]⏳ Đang khởi chạy Scientific Backtest với Cutoff Date: {args.cutoff}...[/bold cyan]")
    engine = BacktestEngine()
    res = engine.run_time_split_backtest(cutoff_date=args.cutoff)

    # 1. Summary Header
    console.print(f"\n[bold green]📊 KẾT QUẢ BACKTEST TIME-BASED (Pancake POS Shop 30224071):[/bold green]")
    console.print(f"• Dataset analyzed: [bold]{res['dataset_total']}[/bold] active products (>= 5 orders)")
    console.print(f"• Train set ({res['train_period']}): [bold]{res['train_size']}[/bold] SKUs (Winners: {res['train_winners_count']})")
    console.print(f"• Validation set ({res['validation_period']}): [bold]{res['validation_size']}[/bold] SKUs (Winners: {res['validation_winners_count']})")

    # 2. Benchmark Table
    table = Table(title="🏆 BENCHMARK SO SÁNH CÁC MÔ HÌNH DỰ ĐOÁN (OUT-OF-SAMPLE VALIDATION)")
    table.add_column("Mô hình", style="bold white")
    table.add_column("Top 5 Prec", justify="center", style="cyan")
    table.add_column("Top 10 Prec", justify="center", style="bold cyan")
    table.add_column("Top 20 Prec", justify="center", style="blue")
    table.add_column("Winner Recall (Top 50)", justify="center", style="bold magenta")
    table.add_column("MAE (Sai số)", justify="right", style="yellow")
    table.add_column("Mean Bias", justify="right", style="red")

    for b in res["benchmark_table"]:
        is_ai = "Product DNA" in b["model"]
        style_row = "bold green" if is_ai else ""
        table.add_row(
            b["model"],
            f"{b['top_5_precision']}%",
            f"{b['top_10_precision']}%",
            f"{b['top_20_precision']}%",
            f"{b['winner_recall_top50']}%",
            f"{b['mae']}",
            f"{b['mean_bias']}",
            style=style_row
        )
    console.print(table)

    # 3. Gap Statistics & Quantiles
    gaps = res["gap_statistics"]
    console.print(f"\n[bold blue]📈 THỐNG KÊ PREDICTION GAP (Actual - Predicted):[/bold blue]")
    console.print(f"• MAE: [yellow]{gaps['mae']}[/yellow]  |  RMSE: [yellow]{gaps['rmse']}[/yellow]  |  Mean Bias: [red]{gaps['mean_bias']}[/red]  |  Std Dev: {gaps['std_dev']}")
    q = gaps["gap_quantiles"]
    console.print(f"• Quantiles: Min={q['min']} | P10={q['p10']} | P25={q['p25']} | Median={q['median']} | P75={q['p75']} | P90={q['p90']} | Max={q['max']}")

    # 4. Blacklist Validation
    bl = res["blacklist_validation"]
    console.print(f"\n[bold red]⛔ KIỂM ĐỊNH HARD BLACKLIST:[/bold red]")
    console.print(f"• Precision: [bold green]{bl['blacklist_precision_pct']}%[/bold green]  |  Recall: [bold cyan]{bl['blacklist_recall_pct']}%[/bold cyan] (True High Risk: {bl['true_high_risk_flagged']}/{bl['total_blacklisted_flagged']})")

    # 5. Cross-Category Validation Matrix
    console.print(f"\n[bold magenta]🧬 CROSS-CATEGORY DNA VALIDATION MATRIX:[/bold magenta]")
    for r in res.get("cross_category_matrix", []):
        mark = "[green]MATCH ✅[/green]" if r["prediction_correct"] else "[yellow]DISCREPANCY ⚠️[/yellow]"
        console.print(f"  • {r['source_winner']} ➔ {r['target_product']} ({r['category_difference']}) | DNA Sim: {r['cross_dna_similarity_pct']}% | Pred: {r['predicted_score']} | Act: {r['actual_performance_score']} | {mark}")


def cmd_audit(args):
    """Run full system integrity and anti-leakage audit."""
    from laos_ads.backtest.audit import SystemAuditEngine
    console.print("[bold cyan]🔍 Đang thực thi Full System & Data Leakage Audit...[/bold cyan]")
    engine = SystemAuditEngine()
    report = engine.run_full_audit()

    console.print(f"\n[bold]AUDIT STATUS:[/bold] {'[bold green]PASS ✅[/bold green]' if report['overall_audit_status'] == 'PASS' else '[bold red]FAIL ❌[/bold red]'}")
    
    # Leakage
    leak = report["leakage_audit"]
    console.print(f"• Data Leakage: {'[green]PASS (No future leakage)[/green]' if leak['status'] == 'PASS' else '[red]FAIL[/red]'}")
    
    # Constant check
    const = report["score_constant_audit"]
    console.print(f"• Score Constant Check: {'[green]PASS (All 6 metrics dynamic & varied)[/green]' if const['status'] == 'PASS' else '[red]FAIL[/red]'}")
    
    # Competition Evidence
    comp = report["competition_evidence_audit"]
    console.print(f"• Evidence Integrity: {'[green]PASS (Timestamped with query & source)[/green]' if comp['status'] == 'PASS' else '[red]FAIL[/red]'}")
    
    # Pattern Samples
    pat = report["pattern_sample_audit"]
    console.print(f"• Pattern Sample Sizes: {'[green]PASS (Low confidence flagged if N < 10)[/green]' if pat['status'] == 'PASS' else '[red]FAIL[/red]'}")
    if "pattern_summary" in pat:
        for k, v in pat["pattern_summary"].items():
            console.print(f"    - {k}: {v}")


def cmd_web(args):
    """Start FastAPI Web MVP application."""
    from laos_ads.web.app import start_server
    start_server(host=args.host, port=args.port)


def main():
    parser = argparse.ArgumentParser(description="🇱🇦 Laos Ads Intelligence CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # web command
    p_web = subparsers.add_parser("web", help="Start Laos Ads Web MVP server")
    p_web.add_argument("--host", default="127.0.0.1", help="Host IP")
    p_web.add_argument("--port", type=int, default=8000, help="Port number")

    # research command
    p_res = subparsers.add_parser("research", help="Run product research for Laos market")
    p_res.add_argument("--count", type=int, default=10, help="Number of products to discover")
    p_res.add_argument("--category", type=str, default=None, help="Filter by category")

    # product command
    p_prod = subparsers.add_parser("product", help="Inspect a specific product")
    p_prod.add_argument("query", type=str, help="Product keyword")

    # dashboard command
    p_dash = subparsers.add_parser("dashboard", help="Start web dashboard")
    p_dash.add_argument("--port", type=int, default=8050, help="Web server port")

    # backtest command
    p_bt = subparsers.add_parser("backtest", help="Run time-split backtest on Pancake historical orders")
    p_bt.add_argument("--cutoff", type=str, default="2026-07-31", help="Train/Validation cutoff date (YYYY-MM-DD)")

    # audit command
    subparsers.add_parser("audit", help="Run full system integrity and anti-leakage audit")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)

    if args.command == "web":
        cmd_web(args)
    elif args.command == "research":
        cmd_research(args)
    elif args.command == "product":
        cmd_product(args)
    elif args.command == "dashboard":
        cmd_dashboard(args)
    elif args.command == "backtest":
        cmd_backtest(args)
    elif args.command == "audit":
        cmd_audit(args)


if __name__ == "__main__":
    main()


