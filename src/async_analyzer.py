"""Async support — concurrent batch analysis."""

import asyncio
from typing import Optional

import aiohttp

from .ai_engine import MiMoEngine
from .data_fetcher import DataFetcher
from .models import AnalysisResult, Pool, Protocol


class AsyncAnalyzer:
    """
    Async DeFi analyzer for batch operations.

    Usage:
        analyzer = AsyncAnalyzer(mimo_api_key="key")
        results = await analyzer.analyze_batch(["aave-v3", "uniswap-v3", "lido"])
    """

    def __init__(
        self,
        mimo_api_key: Optional[str] = None,
        max_concurrent: int = 5,
    ):
        self.ai = MiMoEngine(api_key=mimo_api_key)
        self.fetcher = DataFetcher()
        self.semaphore = asyncio.Semaphore(max_concurrent)

    async def _fetch_protocol(self, session: aiohttp.ClientSession, slug: str) -> dict:
        """Fetch protocol data asynchronously."""
        async with session.get(
            f"https://api.llama.fi/protocol/{slug}", timeout=aiohttp.ClientTimeout(total=30)
        ) as resp:
            return await resp.json()

    async def _analyze_one(
        self, session: aiohttp.ClientSession, slug: str
    ) -> Optional[AnalysisResult]:
        """Analyze a single protocol with rate limiting."""
        async with self.semaphore:
            try:
                raw = await self._fetch_protocol(session, slug)
                ai_result = self.ai.analyze_protocol(raw)

                return AnalysisResult(
                    protocol=raw.get("name", slug),
                    risk_score=ai_result.get("risk_score", 5.0),
                    summary=ai_result.get("summary", ""),
                    tvl=raw.get("tvl", 0),
                    recommendations=ai_result.get("recommendations", []),
                )
            except Exception as e:
                return AnalysisResult(
                    protocol=slug,
                    risk_score=-1,
                    summary=f"Error: {e}",
                    tvl=0,
                )

    async def analyze_batch(self, slugs: list[str]) -> list[AnalysisResult]:
        """
        Analyze multiple protocols concurrently.

        Args:
            slugs: List of protocol slugs to analyze

        Returns:
            List of AnalysisResult objects
        """
        async with aiohttp.ClientSession() as session:
            tasks = [self._analyze_one(session, slug) for slug in slugs]
            results = await asyncio.gather(*tasks, return_exceptions=True)

        return [r for r in results if isinstance(r, AnalysisResult)]

    async def fetch_yields_async(
        self,
        chain: Optional[str] = None,
        min_tvl: float = 1_000_000,
        limit: int = 50,
    ) -> list[Pool]:
        """Fetch yield pools asynchronously."""
        async with aiohttp.ClientSession() as session:
            async with session.get(
                "https://yields.llama.fi/pools",
                timeout=aiohttp.ClientTimeout(total=30),
            ) as resp:
                data = await resp.json()

        pools_raw = data.get("data", [])

        if chain:
            chain_lower = chain.lower()
            pools_raw = [p for p in pools_raw if p.get("chain", "").lower() == chain_lower]

        if min_tvl > 0:
            pools_raw = [p for p in pools_raw if (p.get("tvlUsd", 0) or 0) >= min_tvl]

        pools_raw.sort(key=lambda p: p.get("apy", 0) or 0, reverse=True)

        return [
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
            for p in pools_raw[:limit]
        ]


def run_batch(slugs: list[str], api_key: Optional[str] = None) -> list[AnalysisResult]:
    """Convenience function to run batch analysis synchronously."""
    analyzer = AsyncAnalyzer(mimo_api_key=api_key)
    return asyncio.run(analyzer.analyze_batch(slugs))
