#!/usr/bin/env python3
"""Example: Generate risk report for a protocol."""

import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from analyzer import DeFiAnalyzer


def main():
    parser = argparse.ArgumentParser(description="DeFi Protocol Risk Report")
    parser.add_argument(
        "--protocol", "-p",
        default="uniswap-v3",
        help="Protocol slug (default: uniswap-v3)",
    )
    args = parser.parse_args()

    analyzer = DeFiAnalyzer(
        mimo_api_key=os.getenv("MIMO_API_KEY", "demo")
    )

    print(f"Generating risk report for: {args.protocol}\n")
    report = analyzer.get_risk_report(args.protocol)
    print(report)


if __name__ == "__main__":
    main()
