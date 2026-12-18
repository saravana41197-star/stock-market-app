"""Compatibility interface for market data pending the verified Upstox pipeline."""
from typing import Dict, List, Optional

from utils import get_logger

logger = get_logger("realtime_data")


class RealTimeDataFetcher:
    def get_live_price(self, symbol: str) -> Optional[Dict]:
        logger.warning("DATA UNAVAILABLE for %s: scheduled Upstox ingestion is not configured", symbol)
        return None

    def get_options_chain(self, symbol: str) -> Optional[Dict]:
        logger.warning("DATA UNAVAILABLE for %s options: Upstox ingestion is not configured", symbol)
        return None

    def get_market_sentiment_velocity(self, symbols: List[str]) -> Dict[str, Dict]:
        """Return only calculations backed by available provider observations."""
        sentiment_data = {}
        for symbol in symbols:
            price_data = self.get_live_price(symbol)
            if not price_data:
                continue

            price_momentum = price_data["price_change_pct"]
            volume_momentum = price_data["volume_ratio"]
            sentiment_data[symbol] = {
                "price_momentum": price_momentum,
                "volume_momentum": volume_momentum,
                "sentiment_velocity": (price_momentum * 0.6)
                + ((volume_momentum - 1) * 40 * 0.4),
                "timestamp": price_data.get("timestamp"),
            }
        return sentiment_data

    def get_intraday_trend(self, symbol: str, periods: int = 20) -> Optional[Dict]:
        logger.warning("DATA UNAVAILABLE for %s trend: verified candles are not configured", symbol)
        return None


data_fetcher = RealTimeDataFetcher()


def get_index_data() -> Dict[str, Dict]:
    """Return no index records until verified provider observations are available."""
    return {}


def get_stock_data(symbols: List[str]) -> Dict[str, Dict]:
    """Return no stock records until verified provider observations are available."""
    return {}
