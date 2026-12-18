import unittest

from cache_manager import cached_call
from data_fetcher import fetch_market_news, fetch_price
from advanced_market_analyzer import AdvancedMarketAnalyzer
from dynamic_reason_generator import get_dynamic_reason
from enhanced_intraday_predictor import get_enhanced_intraday_tables
from google_finance_fetcher import get_google_price, get_google_prices
from intraday_predictor import get_index_predictions
from realtime_data import get_index_data, get_stock_data
from stable_predictor import get_stable_predictions


class DataIntegrityTests(unittest.TestCase):
    def test_prediction_interfaces_do_not_emit_fallback_recommendations(self):
        self.assertEqual(
            get_stable_predictions(),
            {
                "Regular Stocks": [],
                "Penny Stocks": [],
                "Mixed Picks": [],
            },
        )
        self.assertEqual(get_index_predictions(), {})
        self.assertEqual(
            get_enhanced_intraday_tables(),
            {
                "Regular Stocks": [],
                "Penny Stocks": [],
                "Mixed Picks": [],
            },
        )

    def test_market_data_interfaces_fail_closed_without_provider(self):
        self.assertEqual(get_index_data(), {})
        self.assertEqual(get_stock_data(["RELIANCE.NS"]), {})
        self.assertEqual(fetch_market_news(), {})
        self.assertIsNone(fetch_price("RELIANCE.NS"))
        self.assertIsNone(get_google_price("RELIANCE"))
        self.assertEqual(get_google_prices(["RELIANCE"]), {})
        self.assertIn("DATA UNAVAILABLE", get_dynamic_reason("RELIANCE", 1.0, "Regular"))

    def test_legacy_analyzer_does_not_fall_back_to_hardcoded_prices(self):
        analyzer = AdvancedMarketAnalyzer()
        self.assertEqual(analyzer.fetch_real_time_prices(), {})
        self.assertIsNone(analyzer.get_fallback_price("RELIANCE"))
        self.assertEqual(analyzer.generate_stock_predictions({}, [], "Intraday"), [])

    def test_cached_call_returns_none_on_provider_error(self):
        def unavailable_provider():
            raise RuntimeError("provider unavailable")

        self.assertIsNone(cached_call("test_provider_error", unavailable_provider)())


if __name__ == "__main__":
    unittest.main()
