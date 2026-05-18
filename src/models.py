"""Data models for DeFi analysis."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Protocol:
    """DeFi protocol metadata."""
    name: str
    slug: str
    chain: str
    category: str
    tvl: float
    change_1d: float = 0.0
    change_7d: float = 0.0
    url: str = ""
    description: str = ""


@dataclass
class Pool:
    """Liquidity pool / yield farm data."""
    protocol: str
    chain: str
    symbol: str
    apy: float
    apy_base: float = 0.0
    apy_reward: float = 0.0
    tvl: float = 0.0
    pool_id: str = ""
    risk: float = 0.0
    il_risk: str = "low"


@dataclass
class RiskReport:
    """AI-generated risk assessment for a protocol."""
    protocol: str
    risk_score: float  # 0-10, lower = safer
    summary: str
    contract_risks: list[str] = field(default_factory=list)
    liquidity_risks: list[str] = field(default_factory=list)
    governance_risks: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    analyzed_at: datetime = field(default_factory=datetime.utcnow)

    def __str__(self) -> str:
        lines = [
            f"=== Risk Report: {self.protocol} ===",
            f"Risk Score: {self.risk_score}/10",
            f"\n{self.summary}",
        ]
        if self.contract_risks:
            lines.append("\nContract Risks:")
            for r in self.contract_risks:
                lines.append(f"  ⚠ {r}")
        if self.recommendations:
            lines.append("\nRecommendations:")
            for r in self.recommendations:
                lines.append(f"  ✓ {r}")
        return "\n".join(lines)


@dataclass
class YieldRecommendation:
    """AI-generated yield farming recommendation."""
    protocol: str
    pool: str
    chain: str
    apy: float
    risk_score: float
    reasoning: str
    confidence: float = 0.0


@dataclass
class AnalysisResult:
    """Result from protocol analysis."""
    protocol: str
    risk_score: float
    summary: str
    tvl: float
    apy_range: tuple[float, float] = (0.0, 0.0)
    top_pools: list[Pool] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
