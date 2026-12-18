"""Compatibility interface for provider-backed news and price data."""
from typing import Dict, List, Optional

from utils import get_logger

logger = get_logger("data_fetcher")


def fetch_page_headlines(url: str, css_select: str = "h2, h3, a") -> List[str]:
    """HTML scraping is disabled; use a documented, permitted news API."""
    logger.warning("DATA UNAVAILABLE: scraping undocumented news pages is disabled")
    return []


def fetch_market_news() -> Dict[str, List[str]]:
    """Return no headlines until the Upstox news collector is configured."""
    logger.warning("DATA UNAVAILABLE: Upstox news ingestion is not configured")
    return {}


def fetch_price(symbol: str, period: str = "1y", interval: str = "1d"):
    """Return no price history until verified Upstox candles are available."""
    logger.warning("DATA UNAVAILABLE for %s: verified historical candles are not configured", symbol)
    return None


def fetch_multiple_prices(symbols: List[str], period: str = "1y") -> Dict[str, Optional[object]]:
    return {symbol: fetch_price(symbol, period=period) for symbol in symbols}
