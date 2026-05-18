# DeFi AI Analyzer 🔍🤖

AI-powered DeFi protocol analyzer using **Xiaomi MiMo** models for intelligent risk assessment, yield optimization, and smart contract analysis.

## Features

- 📊 **Protocol Analysis** — TVL tracking, APY comparison, liquidity depth analysis
- 🛡️ **AI Risk Scoring** — MiMo-powered smart contract risk assessment
- 📈 **Yield Optimizer** — Cross-chain yield farming recommendations
- 🔗 **Multi-chain** — Ethereum, BSC, Polygon, Arbitrum, Solana support
- 🤖 **Natural Language Queries** — Ask questions about any DeFi protocol in plain English
- ⚡ **CLI Interface** — Full command-line tool with rich output
- 💾 **Smart Caching** — TTL-based cache to avoid rate limits
- 📤 **Export** — JSON, CSV, and Markdown report generation
- 🔄 **Async Batch** — Analyze multiple protocols concurrently

## Quick Start

```bash
pip install -r requirements.txt

# Set your MiMo API key
export MIMO_API_KEY="your-mimo-api-key"
```

## CLI Usage

```bash
# Top protocols by TVL
python cli.py top --chain Ethereum --limit 10

# Analyze a protocol
python cli.py analyze aave-v3

# Risk report
python cli.py risk uniswap-v3

# Compare yields
python cli.py yields --chain Ethereum --min-tvl 5000000

# Ask in plain English
python cli.py ask "What are the safest stablecoin pools with >5% APY?"

# Batch analyze
python cli.py batch aave-v3 uniswap-v3 lido makerdao compound-v3

# Export to JSON
python cli.py top --limit 20 --export json
python cli.py yields --chain BSC --export csv
```

## Python API

```python
from src import DeFiAnalyzer

analyzer = DeFiAnalyzer(mimo_api_key="your-key")

# Analyze a protocol
result = analyzer.analyze_protocol("aave-v3")
print(f"Risk: {result.risk_score}/10")
print(f"Summary: {result.summary}")

# Compare yields
pools = analyzer.compare_yields(chain="ethereum", min_tvl=10_000_000)
for pool in pools:
    print(f"{pool.protocol}: {pool.apy}% APY (TVL: ${pool.tvl/1e6:.1f}M)")

# Ask in plain English
answer = analyzer.ask("What are the safest stablecoin pools on Ethereum?")

# Export
print(analyzer.export_json(result))
print(analyzer.export_risk_markdown(analyzer.get_risk_report("aave-v3")))
```

## Async Batch Analysis

```python
from src import AsyncAnalyzer
import asyncio

async def main():
    analyzer = AsyncAnalyzer(mimo_api_key="your-key")
    results = await analyzer.analyze_batch([
        "aave-v3", "uniswap-v3", "lido", "makerdao"
    ])
    for r in results:
        print(f"{r.protocol}: Risk {r.risk_score}/10")

asyncio.run(main())
```

## Architecture

```
┌──────────────────────────────────────────────────┐
│              DeFi AI Analyzer                    │
├──────────────┬────────────────┬──────────────────┤
│  CLI Layer   │  Python API    │  Async Engine    │
│  (click)     │  (sync)        │  (aiohttp)       │
├──────────────┴────────────────┴──────────────────┤
│                 Core Analyzer                     │
│  ┌──────────┐  ┌──────────┐  ┌────────────────┐  │
│  │ Cache    │  │ Export   │  │ AI Engine      │  │
│  │ (TTL)    │  │ (JSON/   │  │ (MiMo API)     │  │
│  │          │  │  CSV/MD) │  │                │  │
│  └──────────┘  └──────────┘  └────────────────┘  │
├─────────────────────────────────────────────────-─┤
│              Data Fetcher (DeFiLlama)             │
└──────────────────────────────────────────────────┘
```

## Configuration

```bash
# Required
export MIMO_API_KEY="your-mimo-api-key"

# Optional
export MIMO_API_URL="https://api.xiaomimimo.com/v1"
export DEFILLAMA_API_URL="https://api.llama.fi"
```

## Tech Stack

- **Python 3.10+**
- **Xiaomi MiMo API** — AI inference (V2.5 reasoning model)
- **DeFiLlama API** — On-chain TVL and yield data
- **Click** — CLI framework
- **Rich** — Terminal formatting
- **aiohttp** — Async HTTP
- **Pandas** — Data analysis

## License

MIT

## Built with MiMo

This project uses [Xiaomi MiMo](https://mimo.xiaomi.com/) as the primary AI engine for risk assessment and natural language analysis. MiMo's reasoning capabilities enable deeper protocol understanding compared to traditional heuristic approaches.
