"""CLI interface for DeFi AI Analyzer."""

import asyncio
import json
import os
import sys
from typing import Optional

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from analyzer import DeFiAnalyzer

console = Console()


def get_analyzer() -> DeFiAnalyzer:
    key = os.getenv("MIMO_API_KEY", "")
    if not key:
        console.print("[yellow]Warning: MIMO_API_KEY not set, AI features disabled[/]")
    return DeFiAnalyzer(mimo_api_key=key or None)


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """DeFi AI Analyzer — AI-powered DeFi protocol analysis."""
    pass


@cli.command()
@click.option("--chain", "-c", default=None, help="Filter by chain")
@click.option("--limit", "-l", default=10, help="Number of protocols")
@click.option("--export", "-e", type=click.Choice(["json", "csv"]), default=None)
def top(chain: Optional[str], limit: int, export: Optional[str]):
    """Show top DeFi protocols by TVL."""
    analyzer = get_analyzer()

    with console.status("Fetching protocols..."):
        protocols = analyzer.top_protocols(chain=chain, limit=limit)

    if export == "json":
        data = [
            {"name": p.name, "tvl": p.tvl, "change_1d": p.change_1d, "category": p.category}
            for p in protocols
        ]
        click.echo(json.dumps(data, indent=2))
        return

    if export == "csv":
        click.echo("name,tvl,change_1d,category")
        for p in protocols:
            click.echo(f"{p.name},{p.tvl},{p.change_1d},{p.category}")
        return

    table = Table(title=f"Top {limit} DeFi Protocols" + (f" on {chain}" if chain else ""))
    table.add_column("#", style="dim")
    table.add_column("Protocol", style="bold")
    table.add_column("TVL", justify="right")
    table.add_column("24h", justify="right")
    table.add_column("Category", style="cyan")

    for i, p in enumerate(protocols, 1):
        tvl_str = f"${p.tvl / 1e9:.2f}B" if p.tvl > 1e9 else f"${p.tvl / 1e6:.1f}M"
        change = f"[green]+{p.change_1d:.1f}%[/]" if p.change_1d > 0 else f"[red]{p.change_1d:.1f}%[/]"
        table.add_row(str(i), p.name, tvl_str, change, p.category)

    console.print(table)


@cli.command()
@click.argument("slug")
@click.option("--export", "-e", type=click.Choice(["json", "text"]), default="text")
def analyze(slug: str, export: Optional[str]):
    """Analyze a DeFi protocol by slug (e.g., aave-v3, uniswap-v3)."""
    analyzer = get_analyzer()

    with console.status(f"Analyzing {slug}..."):
        result = analyzer.analyze_protocol(slug)

    if export == "json":
        data = {
            "protocol": result.protocol,
            "risk_score": result.risk_score,
            "tvl": result.tvl,
            "summary": result.summary,
            "recommendations": result.recommendations,
        }
        click.echo(json.dumps(data, indent=2))
        return

    risk_color = "green" if result.risk_score < 4 else "yellow" if result.risk_score < 7 else "red"
    console.print(Panel(
        f"[bold]{result.protocol}[/bold]\n"
        f"Risk Score: [{risk_color}]{result.risk_score}/10[/]\n"
        f"TVL: ${result.tvl / 1e9:.2f}B\n\n"
        f"{result.summary}",
        title="Protocol Analysis",
        border_style=risk_color,
    ))

    if result.recommendations:
        console.print("\n[bold]Recommendations:[/]")
        for rec in result.recommendations:
            console.print(f"  [green]✓[/] {rec}")


@cli.command()
@click.argument("slug")
def risk(slug: str):
    """Generate detailed risk report for a protocol."""
    analyzer = get_analyzer()

    with console.status(f"Generating risk report for {slug}..."):
        report = analyzer.get_risk_report(slug)

    risk_color = "green" if report.risk_score < 4 else "yellow" if report.risk_score < 7 else "red"

    console.print(f"\n[bold]=== Risk Report: {report.protocol} ===[/]")
    console.print(f"Risk Score: [{risk_color}]{report.risk_score}/10[/]\n")
    console.print(report.summary)

    if report.contract_risks:
        console.print("\n[bold red]Contract Risks:[/]")
        for r in report.contract_risks:
            console.print(f"  [red]⚠[/] {r}")

    if report.liquidity_risks:
        console.print("\n[bold yellow]Liquidity Risks:[/]")
        for r in report.liquidity_risks:
            console.print(f"  [yellow]⚠[/] {r}")

    if report.governance_risks:
        console.print("\n[bold yellow]Governance Risks:[/]")
        for r in report.governance_risks:
            console.print(f"  [yellow]⚠[/] {r}")

    if report.recommendations:
        console.print("\n[bold green]Recommendations:[/]")
        for r in report.recommendations:
            console.print(f"  [green]✓[/] {r}")


@cli.command()
@click.option("--chain", "-c", default=None, help="Filter by chain")
@click.option("--min-tvl", default=1_000_000, help="Min TVL in USD")
@click.option("--limit", "-l", default=15, help="Max pools")
@click.option("--export", "-e", type=click.Choice(["json", "csv"]), default=None)
def yields(chain: Optional[str], min_tvl: int, limit: int, export: Optional[str]):
    """Compare yield pools across protocols."""
    analyzer = get_analyzer()

    with console.status("Fetching yield data..."):
        pools = analyzer.compare_yields(chain=chain, min_tvl=min_tvl, limit=limit)

    if export == "json":
        data = [
            {"protocol": p.protocol, "symbol": p.symbol, "apy": p.apy, "tvl": p.tvl, "chain": p.chain}
            for p in pools
        ]
        click.echo(json.dumps(data, indent=2))
        return

    if export == "csv":
        click.echo("protocol,symbol,apy,tvl,chain")
        for p in pools:
            click.echo(f"{p.protocol},{p.symbol},{p.apy},{p.tvl},{p.chain}")
        return

    table = Table(title="Top Yield Pools" + (f" on {chain}" if chain else ""))
    table.add_column("#", style="dim")
    table.add_column("Protocol", style="bold")
    table.add_column("Pool")
    table.add_column("APY", justify="right")
    table.add_column("TVL", justify="right")
    table.add_column("Chain")

    for i, pool in enumerate(pools, 1):
        tvl_str = f"${pool.tvl / 1e6:.1f}M" if pool.tvl > 1e6 else f"${pool.tvl / 1e3:.0f}K"
        apy_color = "green" if pool.apy > 10 else "yellow" if pool.apy > 5 else "white"
        table.add_row(
            str(i),
            pool.protocol,
            pool.symbol,
            f"[{apy_color}]{pool.apy:.2f}%[/]",
            tvl_str,
            pool.chain,
        )

    console.print(table)


@cli.command()
@click.argument("question", nargs=-1, required=True)
def ask(question: tuple):
    """Ask a natural language question about DeFi."""
    analyzer = get_analyzer()
    q = " ".join(question)

    with console.status("Thinking..."):
        answer = analyzer.ask(q)

    console.print(Panel(answer, title="AI Answer", border_style="cyan"))


@cli.command()
@click.argument("slugs", nargs=-1, required=True)
@click.option("--chain", "-c", default=None, help="Filter yields by chain")
@click.option("--export", "-e", type=click.Choice(["json", "text"]), default="text")
def batch(slugs: tuple, chain: Optional[str], export: Optional[str]):
    """Batch analyze multiple protocols at once."""
    analyzer = get_analyzer()
    results = []

    with console.status(f"Analyzing {len(slugs)} protocols..."):
        for slug in slugs:
            try:
                result = analyzer.analyze_protocol(slug)
                results.append(result)
            except Exception as e:
                console.print(f"[red]Error analyzing {slug}: {e}[/]")

    if export == "json":
        data = [
            {"protocol": r.protocol, "risk_score": r.risk_score, "tvl": r.tvl, "summary": r.summary}
            for r in results
        ]
        click.echo(json.dumps(data, indent=2))
        return

    table = Table(title="Batch Analysis Results")
    table.add_column("Protocol", style="bold")
    table.add_column("Risk", justify="right")
    table.add_column("TVL", justify="right")
    table.add_column("Summary", max_width=50)

    for r in results:
        risk_color = "green" if r.risk_score < 4 else "yellow" if r.risk_score < 7 else "red"
        tvl_str = f"${r.tvl / 1e9:.2f}B" if r.tvl > 1e9 else f"${r.tvl / 1e6:.1f}M"
        table.add_row(
            r.protocol,
            f"[{risk_color}]{r.risk_score}/10[/]",
            tvl_str,
            r.summary[:100] + "..." if len(r.summary) > 100 else r.summary,
        )

    console.print(table)


if __name__ == "__main__":
    cli()
