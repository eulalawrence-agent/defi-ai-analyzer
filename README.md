# DeFi AI Analyzer 🔍🤖

AI-powered DeFi protocol analyzer using **Xiaomi MiMo** models for intelligent risk assessment, yield optimization, and smart contract analysis.

## Features

- 📊 **Protocol Analysis** — TVL tracking, APY comparison, liquidity depth analysis
- 🛡️ **AI Risk Scoring** — MiMo-powered smart contract risk assessment
- 📈 **Yield Optimizer** — Cross-chain yield farming recommendations
- 🔗 **Multi-chain** — Ethereum, BSC, Polygon, Arbitrum, Solana support
- 🤖 **Natural Language Queries** — Ask questions about any DeFi protocol in plain English

## Quick Start

```bash
pip install -r requirements.txt
```

```python
from defi_analyzer import DeFiAnalyzer

analyzer = DeFiAnalyzer(mimo_api_key="your-key")

# Analyze a protocol
result = analyzer.analyze_protocol("aave-v3")
print(result.risk_score)  # 8.5/10
print(result.summary)     # AI-generated analysis

# Compare yields
pools = analyzer.compare_yields(chain="ethereum", min_tvl=10_000_000)
for pool in pools:
    print(f"{pool.protocol}: {pool.apy}% APY (Risk: {pool.risk}/10)")

# Ask in plain English
answer = analyzer.ask("What are the safest stablecoin pools on Ethereum with >5% APY?")
print(answer)
```

## Architecture

```
┌─────────────────────────────────────────┐
│           DeFi AI Analyzer              │
├─────────────┬───────────────┬───────────┤
│ Data Layer  │  AI Engine    │  Output   │
│             │               │           │
│ DeFiLlama   │  MiMo API     │  Reports  │
│ Dune        │  Risk Model   │  Alerts   │
│ On-chain    │  NLP Parser   │  API      │
└─────────────┴───────────────┴───────────┘
```

## Configuration

```bash
export MIMO_API_KEY="your-mimo-api-key"
export DEFILLAMA_API_URL="https://api.llama.fi"
```

## Examples

```bash
# Analyze top DeFi protocols
python examples/analyze_protocols.py

# Yield comparison across chains
python examples/yield_comparison.py

# Risk report for specific protocol
python examples/risk_report.py --protocol uniswap-v3
```

## Tech Stack

- **Python 3.10+**
- **Xiaomi MiMo API** — AI inference (V2.5 reasoning model)
- **DeFiLlama API** — On-chain TVL and yield data
- **Web3.py / Solana.py** — Direct blockchain interaction
- **Pandas** — Data analysis and aggregation

## License

MIT

## Built with MiMo

This project uses [Xiaomi MiMo](https://mimo.xiaomi.com/) as the primary AI engine for risk assessment and natural language analysis. MiMo's reasoning capabilities enable deeper protocol understanding compared to traditional heuristic approaches.
