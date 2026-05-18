"""Data fetcher — pulls DeFi data from DeFiLlama and on-chain sources."""

import os
from typing import Optional

import requests

DEFILLAMA_BASE = os.getenv("DEFILLAMA_API_URL", "https://api.llama.fi")


class DataFetcher:
    """Fetches DeFi protocol and pool data from DeFiLlama."""

    def __init__(self, base_url: str = DEFILLAMA_BASE):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "DeFi-AI-Analyzer/0.1"})

    def get_protocols(self, chain: Optional[str] = None) -> list[dict]:
        """Fetch all protocols, optionally filtered by chain."""
        resp = self.session.get(f"{self.base_url}/protocols", timeout=30)
        resp.raise_for_status()
        protocols = resp.json()

        if chain:
            chain_lower = chain.lower()
            protocols = [
                p for p in protocols
                if chain_lower in [c.lower() for c in p.get("chains", [])]
            ]

        return protocols

    def get_protocol(self, slug: str) -> dict:
        """Fetch detailed data for a specific protocol."""
        resp = self.session.get(f"{self.base_url}/protocol/{slug}", timeout=30)
        resp.raise_for_status()
        return resp.json()

    def get_tvl(self, slug: str) -> float:
        """Get current TVL for a protocol."""
        data = self.get_protocol(slug)
        return data.get("tvl", 0)

    def get_yields(
        self,
        chain: Optional[str] = None,
        min_tvl: float = 0,
        limit: int = 50,
    ) -> list[dict]:
        """Fetch yield pools from DeFiLlama yields endpoint."""
        resp = self.session.get(
            "https://yields.llama.fi/pools", timeout=30
        )
        resp.raise_for_status()
        pools = resp.json().get("data", [])

        if chain:
            chain_lower = chain.lower()
            pools = [p for p in pools if p.get("chain", "").lower() == chain_lower]

        if min_tvl > 0:
            pools = [p for p in pools if (p.get("tvlUsd", 0) or 0) >= min_tvl]

        pools.sort(key=lambda p: p.get("apy", 0) or 0, reverse=True)
        return pools[:limit]

    def get_stablecoins(self) -> list[dict]:
        """Fetch stablecoin data."""
        resp = self.session.get(
            f"{self.base_url}/stablecoins", timeout=30
        )
        resp.raise_for_status()
        return resp.json().get("peggedAssets", [])

    def get_chains_tvl(self) -> list[dict]:
        """Fetch TVL by chain."""
        resp = self.session.get(f"{self.base_url}/v2/chains", timeout=30)
        resp.raise_for_status()
        return resp.json()
