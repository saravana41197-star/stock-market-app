"""Compatibility interface for timestamped, provider-backed news analysis."""
from typing import Dict, List


class DynamicReasonGenerator:
    def get_current_news_trends(self) -> Dict[str, List[str]]:
        return {
            "positive_events": [],
            "negative_events": [],
            "neutral_events": [],
        }

    def generate_dynamic_reason(self, stock_symbol: str, score: float, category: str) -> str:
        return "DATA UNAVAILABLE: timestamped provider news is not configured."


dynamic_reason_generator = DynamicReasonGenerator()


def get_dynamic_reason(stock_symbol: str, score: float, category: str) -> str:
    return dynamic_reason_generator.generate_dynamic_reason(stock_symbol, score, category)
