"""DeFi AI Analyzer — AI-powered DeFi protocol analysis using Xiaomi MiMo."""

__version__ = "0.2.0"

from .analyzer import DeFiAnalyzer
from .async_analyzer import AsyncAnalyzer, run_batch
from .cache import Cache, get_cache
from .export import analysis_to_markdown, pools_to_csv, protocols_to_csv, risk_report_to_markdown, to_json
from .models import AnalysisResult, Pool, Protocol, RiskReport, YieldRecommendation

__all__ = [
    "DeFiAnalyzer",
    "AsyncAnalyzer",
    "run_batch",
    "Cache",
    "get_cache",
    "Protocol",
    "Pool",
    "RiskReport",
    "AnalysisResult",
    "YieldRecommendation",
    "to_json",
    "protocols_to_csv",
    "pools_to_csv",
    "risk_report_to_markdown",
    "analysis_to_markdown",
]
