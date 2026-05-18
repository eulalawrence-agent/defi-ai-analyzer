"""Main analyzer — combines data fetching with AI analysis and caching."""

import os
from typing import Optional

from .ai_engine import MiMoEngine
from .cache import Cache, get_cache
from .data_fetcher import DataFetcher
from .export import analysis_to_markdown, protocols_to_csv, pools_to_csv, risk_report_to_markdown, to_json
from .models import AnalysisResult, Pool, Protocol, RiskReport, YieldRecommendation


class DeFiAnalyzer:
    """
    AI-powered DeFi protocol analyzer using Xiaomi MiMo.

    Usage:
        analyzer = DeFiAnalyzer(mimo_api_key="your-key")
        result = analyzer.analyze_protocol("aave-v3")

    Features:
        - Protocol analysis with AI risk scoring
        - Yield comparison across chains
        - Natural language Q&A about DeFi
        - Built-in caching (5 min TTL)
        - Export to JSON, CSV, Markdown
    """

    def __init__(
        self,
        mimo_api_key: Optional[str] = None,
        defillama_url: Optional[str] = None,
        cache_ttl: int = 300,
    ):
        self.ai = MiMoEngine(api_key=mimo_api_key)
        self.fetcher = DataFetcher(
            base_url=defillama_url or os.getenv(
                "DEFILLAMA_API_URL", "https://api.llama.fi"
            )
        )
        self.cache = get_cache(ttl=cache_ttl)

    def analyze_protocol(self, slug: str) -> AnalysisResult:
        """
        Analyze a single DeFi protocol with caching.

        Args:
            slug: Protocol slug on DeFiLlama (e.g., "aave-v3", "uniswap-v3")

        Returns:
            AnalysisResult with risk score, summary, and recommendations
        """
        cache_key = f"analysis:{slug}"
        cached = self.cache.get(cache_key)
        if cached:
            return AnalysisResult(**cached)

        raw = self.fetcher.get_protocol(slug)
        ai_result = self.ai.analyze_protocol(raw)

        top_pools = []
        for pool_data in raw.get("poolData", [])[:5]:
            top_pools.append(
                Pool(
                    protocol=slug,
                    chain=pool_data.get("chain", ""),
                    symbol=pool_data.get("symbol", ""),
                    apy=pool_data.get("apy", 0),
                    tvl=pool_data.get("tvlUsd", 0),
                )
            )

        result = AnalysisResult(
            protocol=raw.get("name", slug),
            risk_score=ai_result.get("risk_score", 5.0),
            summary=ai_result.get("summary", ""),
            tvl=raw.get("tvl", 0),
            top_pools=top_pools,
            recommendations=ai_result.get("recommendations", []),
        )

        self.cache.set(cache_key, result.__dict__)
        return result

    def get_risk_report(self, slug: str) -> RiskReport:
        """
        Generate detailed risk report for a protocol.

        Args:
            slug: Protocol slug on DeFiLlama

        Returns:
            RiskReport with comprehensive risk assessment
        """
        cache_key = f"risk:{slug}"
        cached = self.cache.get(cache_key)
        if cached:
            return RiskReport(**cached)

        raw = self.fetcher.get_protocol(slug)
        ai_result = self.ai.analyze_protocol(raw)

        report = RiskReport(
            protocol=raw.get("name", slug),
            risk_score=ai_result.get("risk_score", 5.0),
            summary=ai_result.get("summary", ""),
            contract_risks=ai_result.get("contract_risks", []),
            liquidity_risks=ai_result.get("liquidity_risks", []),
            governance_risks=ai_result.get("governance_risks", []),
            recommendations=ai_result.get("recommendations", []),
        )

        self.cache.set(cache_key, report.__dict__)
        return report

    def compare_yields(
        self,
        chain: Optional[str] = None,
        min_tvl: float = 1_000_000,
        limit: int = 20,
    ) -> list[Pool]:
        """
        Compare yield pools across protocols.

        Args:
            chain: Filter by chain (e.g., "Ethereum", "BSC")
            min_tvl: Minimum TVL filter in USD
            limit: Max number of pools to return

        Returns:
            List of Pool objects sorted by risk-adjusted APY
        """
        cache_key = f"yields:{chain}:{min_tvl}:{limit}"
        cached = self.cache.get(cache_key)
        if cached:
            return [Pool(**p) for p in cached]

        raw_pools = self.fetcher.get_yields(
            chain=chain, min_tvl=min_tvl, limit=limit
        )

        pools = []
        for p in raw_pools:
            pools.append(
                Pool(
                    protocol=p.get("project", ""),
                    chain=p.get("chain", ""),
                    symbol=p.get("symbol", ""),
                    apy=p.get("apy", 0) or 0,
                    apy_base=p.get("apyBase", 0) or 0,
                    apy_reward=p.get("apyReward", 0) or 0,
                    tvl=p.get("tvlUsd", 0) or 0,
                    pool_id=p.get("pool", ""),
                    il_risk=p.get("ilRisk", "unknown"),
                )
            )

        self.cache.set(cache_key, [p.__dict__ for p in pools])
        return pools

    def ask(self, question: str) -> str:
        """
        Ask a natural language question about DeFi.

        Args:
            question: Plain English question about DeFi

        Returns:
            AI-generated answer
        """
        return self.ai.ask(question)

    def top_protocols(
        self, chain: Optional[str] = None, limit: int = 10
    ) -> list[Protocol]:
        """
        Get top DeFi protocols by TVL.

        Args:
            chain: Filter by chain
            limit: Number of protocols to return

        Returns:
            List of Protocol objects sorted by TVL
        """
        cache_key = f"top:{chain}:{limit}"
        cached = self.cache.get(cache_key)
        if cached:
            return [Protocol(**p) for p in cached]

        raw_protocols = self.fetcher.get_protocols(chain=chain)

        protocols = []
        for p in raw_protocols[:limit]:
            protocols.append(
                Protocol(
                    name=p.get("name", ""),
                    slug=p.get("slug", ""),
                    chain=", ".join(p.get("chains", [])),
                    category=p.get("category", ""),
                    tvl=p.get("tvl", 0),
                    change_1d=p.get("change_1d", 0) or 0,
                    change_7d=p.get("change_7d", 0) or 0,
                    url=p.get("url", ""),
                    description=p.get("description", ""),
                )
            )

        self.cache.set(cache_key, [p.__dict__ for p in protocols])
        return protocols

    # Export methods
    def export_json(self, data: object, pretty: bool = True) -> str:
        """Export any data to JSON string."""
        return to_json(data, pretty=pretty)

    def export_protocols_csv(self, protocols: list[Protocol]) -> str:
        """Export protocols to CSV."""
        return protocols_to_csv(protocols)

    def export_pools_csv(self, pools: list[Pool]) -> str:
        """Export pools to CSV."""
        return pools_to_csv(pools)

    def export_risk_markdown(self, report: RiskReport) -> str:
        """Export risk report to Markdown."""
        return risk_report_to_markdown(report)

    def export_analysis_markdown(self, result: AnalysisResult) -> str:
        """Export analysis result to Markdown."""
        return analysis_to_markdown(result)

    def cache_stats(self) -> dict:
        """Return cache statistics."""
        return self.cache.stats()

    def clear_cache(self) -> None:
        """Clear all cached data."""
        self.cache.clear()
