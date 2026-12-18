"""Compatibility interface; Google Finance has no verified public market-data API."""
from typing import Dict, List, Optional

from utils import get_logger

logger = get_logger("google_finance_fetcher")


def get_google_prices(stock_names: List[str]) -> Dict[str, float]:
    logger.warning("DATA UNAVAILABLE: Google Finance scraping is disabled")
    return {}


def get_google_price(name: str) -> Optional[float]:
    logger.warning("DATA UNAVAILABLE for %s: Google Finance scraping is disabled", name)
    return None
