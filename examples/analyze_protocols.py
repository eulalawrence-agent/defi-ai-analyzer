#!/usr/bin/env python3
"""Example: Analyze top DeFi protocols."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from analyzer import DeFiAnalyzer


def main():
    analyzer = DeFiAnalyzer(
        mimo_api_key=os.getenv("MIMO_API_KEY", "demo")
    )

    print("=== Top 10 DeFi Protocols by TVL ===\n")
    protocols = analyzer.top_protocols(limit=10)

    for i, p in enumerate(protocols, 1):
        tvl_b = p.tvl / 1e9
        change = f"+{p.change_1d:.1f}%" if p.change_1d > 0 else f"{p.change_1d:.1f}%"
        print(f"{i:2}. {p.name:<20} TVL: ${tvl_b:>8.2f}B  24h: {change:>7}  [{p.category}]")

    print("\n\n=== AI Risk Analysis: Aave V3 ===\n")
    result = analyzer.analyze_protocol("aave-v3")
    print(f"Risk Score: {result.risk_score}/10")
    print(f"TVL: ${result.tvl / 1e9:.2f}B")
    print(f"\n{result.summary}")

    if result.recommendations:
        print("\nRecommendations:")
        for rec in result.recommendations:
            print(f"  ✓ {rec}")


if __name__ == "__main__":
    main()
