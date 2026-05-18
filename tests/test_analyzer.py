"""Tests for DeFi AI Analyzer."""

import pytest
from unittest.mock import Mock, patch

from src.models import Protocol, Pool, RiskReport, AnalysisResult


class TestModels:
    def test_protocol_creation(self):
        p = Protocol(
            name="Aave V3",
            slug="aave-v3",
            chain="Ethereum",
            category="Lending",
            tvl=10_000_000_000,
        )
        assert p.name == "Aave V3"
        assert p.tvl == 10_000_000_000

    def test_pool_creation(self):
        pool = Pool(
            protocol="uniswap-v3",
            chain="Ethereum",
            symbol="USDC-ETH",
            apy=12.5,
            tvl=50_000_000,
        )
        assert pool.apy == 12.5
        assert pool.il_risk == "low"  # default

    def test_risk_report_str(self):
        report = RiskReport(
            protocol="Aave V3",
            risk_score=2.5,
            summary="Very safe lending protocol",
            contract_risks=["Centralized oracle dependency"],
            recommendations=["Diversify collateral types"],
        )
        output = str(report)
        assert "Aave V3" in output
        assert "2.5/10" in output
        assert "Centralized oracle" in output

    def test_analysis_result(self):
        result = AnalysisResult(
            protocol="Uniswap V3",
            risk_score=3.0,
            summary="Leading DEX",
            tvl=5_000_000_000,
        )
        assert result.risk_score == 3.0
        assert result.top_pools == []  # default


class TestAnalyzer:
    @patch("src.data_fetcher.requests.Session")
    def test_fetcher_init(self, mock_session):
        from src.data_fetcher import DataFetcher
        fetcher = DataFetcher()
        assert fetcher.base_url == "https://api.llama.fi"

    @patch("src.ai_engine.requests.Session")
    def test_ai_engine_init(self, mock_session):
        from src.ai_engine import MiMoEngine
        engine = MiMoEngine(api_key="test-key")
        assert engine.api_key == "test-key"
