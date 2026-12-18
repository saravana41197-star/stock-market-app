"""Compatibility interface for the retired synthetic stock-pick generator."""
import os
from typing import Dict, List

from utils import get_logger

logger = get_logger("stable_predictor")


class StablePredictor:
    def __init__(self):
        self.prediction_file = os.path.join("predictions_cache", "daily_predictions.json")

    def get_or_generate_predictions(self) -> Dict[str, List[Dict]]:
        """Return empty categories until forecasts are backed by verified data."""
        logger.warning("Stock picks unavailable until verified market data is configured")
        return {
            "Regular Stocks": [],
            "Penny Stocks": [],
            "Mixed Picks": [],
        }


stable_predictor = StablePredictor()


def get_stable_predictions() -> Dict[str, List[Dict]]:
    """Return no stock picks rather than synthetic or stale recommendations."""
    return stable_predictor.get_or_generate_predictions()
