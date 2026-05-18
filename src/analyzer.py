"""Main analyzer — combines data fetching with AI analysis."""

import os
from typing import Optional

from .ai_engine import MiMoEngine
from .data_fetcher import DataFetcher
from .models import AnalysisResult, Pool, Protocol, RiskReport, YieldRecommendation


class DeFiAnalyzer:
    """
    AI-powered DeFi protocol analyzer using Xiaomi MiMo.

    Usage:
        analyzer = DeFiAnalyzer(mimo_api_key="your-key")
        result = analyzer.analyze_protocol("aave-v3")
    """

    def __init__(
        self,
        mimo_api_key: Optional[str] = None,
        defillama_url: Optional[str] = None,
    ):
        self.ai = MiMoEngine(api_key=mimo_api_key)
        self.fetcher = DataFetcher(
            base_url=defillama_url or os.getenv(
                "DEFILLAMA_API_URL", "https://api.llama.fi"
            )
        )

    def analyze_protocol(self, slug: str) -> AnalysisResult:
        """
        Analyze a single DeFi protocol.

        Args:
            slug: Protocol slug on DeFiLlama (e.g., "aave-v3", "uniswap-v3")

        Returns:
            AnalysisResult with risk score, summary, and recommendations
        """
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

        return AnalysisResult(
            protocol=raw.get("name", slug),
            risk_score=ai_result.get("risk_score", 5.0),
            summary=ai_result.get("summary", ""),
            tvl=raw.get("tvl", 0),
            top_pools=top_pools,
            recommendations=ai_result.get("recommendations", []),
        )

    def get_risk_report(self, slug: str) -> RiskReport:
        """
        Generate detailed risk report for a protocol.

        Args:
            slug: Protocol slug on DeFiLlama

        Returns:
            RiskReport with comprehensive risk assessment
        """
        raw = self.fetcher.get_protocol(slug)
        ai_result = self.ai.analyze_protocol(raw)

        return RiskReport(
            protocol=raw.get("name", slug),
            risk_score=ai_result.get("risk_score", 5.0),
            summary=ai_result.get("summary", ""),
            contract_risks=ai_result.get("contract_risks", []),
            liquidity_risks=ai_result.get("liquidity_risks", []),
            governance_risks=ai_result.get("governance_risks", []),
            recommendations=ai_result.get("recommendations", []),
        )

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

        return protocols
