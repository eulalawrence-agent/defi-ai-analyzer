"""AI Engine — Xiaomi MiMo integration for DeFi analysis."""

import json
import os
from typing import Optional

import requests

MIMO_API_BASE = os.getenv(
    "MIMO_API_URL", "https://api.xiaomimimo.com/v1"
)


class MiMoEngine:
    """Xiaomi MiMo AI engine for DeFi protocol analysis."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("MIMO_API_KEY", "")
        self.base_url = MIMO_API_BASE
        self.session = requests.Session()
        if self.api_key:
            self.session.headers.update({
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            })

    def _chat(self, system_prompt: str, user_prompt: str) -> str:
        """Send a chat completion request to MiMo API."""
        payload = {
            "model": "mimo-v2.5",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.3,
            "max_tokens": 2048,
        }
        resp = self.session.post(
            f"{self.base_url}/chat/completions",
            json=payload,
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]

    def analyze_protocol(self, protocol_data: dict) -> dict:
        """AI-powered protocol risk analysis."""
        system = (
            "You are a DeFi security analyst. Analyze the given protocol data "
            "and provide a risk assessment. Return JSON with keys: "
            "risk_score (0-10, lower=safer), summary, contract_risks (list), "
            "liquidity_risks (list), governance_risks (list), recommendations (list)."
        )
        user = f"Analyze this DeFi protocol:\n\n{json.dumps(protocol_data, indent=2, default=str)[:4000]}"

        try:
            result = self._chat(system, user)
            # Try to extract JSON from response
            if "```json" in result:
                result = result.split("```json")[1].split("```")[0]
            elif "```" in result:
                result = result.split("```")[1].split("```")[0]
            return json.loads(result.strip())
        except (json.JSONDecodeError, IndexError):
            return {
                "risk_score": 5.0,
                "summary": result if "result" in dir() else "Analysis unavailable",
                "contract_risks": [],
                "liquidity_risks": [],
                "governance_risks": [],
                "recommendations": [],
            }

    def compare_yields(self, pools_data: list[dict]) -> list[dict]:
        """AI-powered yield comparison and ranking."""
        system = (
            "You are a DeFi yield optimizer. Given a list of yield pools, "
            "rank them by risk-adjusted return. Return JSON array with objects: "
            "protocol, pool, chain, apy, risk_score, reasoning, confidence."
        )
        user = f"Compare and rank these yield pools:\n\n{json.dumps(pools_data[:20], indent=2, default=str)}"

        try:
            result = self._chat(system, user)
            if "```json" in result:
                result = result.split("```json")[1].split("```")[0]
            elif "```" in result:
                result = result.split("```")[1].split("```")[0]
            return json.loads(result.strip())
        except (json.JSONDecodeError, IndexError):
            return []

    def ask(self, question: str, context: Optional[dict] = None) -> str:
        """Natural language query about DeFi protocols."""
        system = (
            "You are a DeFi expert assistant. Answer questions about "
            "decentralized finance protocols, yields, risks, and strategies. "
            "Be concise and data-driven."
        )
        prompt = question
        if context:
            prompt = f"Context:\n{json.dumps(context, indent=2, default=str)[:2000]}\n\nQuestion: {question}"

        return self._chat(system, prompt)
