#!/usr/bin/env python3
"""Example: Compare yields across chains."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from analyzer import DeFiAnalyzer


def main():
    analyzer = DeFiAnalyzer(
        mimo_api_key=os.getenv("MIMO_API_KEY", "demo")
    )

    chains = ["Ethereum", "BSC", "Arbitrum"]

    for chain in chains:
        print(f"\n=== Top Yield Pools on {chain} ===\n")
        pools = analyzer.compare_yields(chain=chain, min_tvl=5_000_000, limit=10)

        for i, pool in enumerate(pools, 1):
            tvl_m = pool.tvl / 1e6
            print(
                f"{i:2}. {pool.protocol:<15} {pool.symbol:<20} "
                f"APY: {pool.apy:>8.2f}%  TVL: ${tvl_m:>8.1f}M  "
                f"IL Risk: {pool.il_risk}"
            )


if __name__ == "__main__":
    main()
