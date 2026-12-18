import sqlite3
import unittest
from pathlib import Path


SCHEMA_PATH = Path(__file__).resolve().parents[1] / "cloudflare" / "schema.sql"


class D1SchemaTests(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.connection.execute(
            """
            INSERT INTO ingestion_runs (
                run_id, scheduled_at, started_at, status
            ) VALUES ('run-1', '2026-12-18T03:45:00Z', '2026-12-18T03:45:02Z', 'succeeded')
            """
        )
        self.connection.execute(
            """
            INSERT INTO forecasts (
                forecast_id, instrument_key, horizon_minutes, horizon_basis,
                boundary_at, issued_at, input_cutoff_provider_ts,
                model_version, prediction_json
            ) VALUES (
                'forecast-1', 'NSE_INDEX|Nifty 50', 60, 'trading_minutes',
                '2026-12-18T03:45:00Z', '2026-12-18T03:45:03Z',
                '2026-12-18T03:45:00Z', 'model-v1', '{"price": 25000}'
            )
            """
        )

    def tearDown(self):
        self.connection.close()

    def test_observations_store_all_freshness_timestamps(self):
        columns = {
            row[1]
            for row in self.connection.execute("PRAGMA table_info(market_observations)")
        }
        self.assertTrue(
            {"exchange_ts", "provider_ts", "received_at", "freshness_ms"}.issubset(columns)
        )

    def test_forecasts_are_immutable_and_unique_per_boundary(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                "UPDATE forecasts SET prediction_json = '{}' WHERE forecast_id = 'forecast-1'"
            )

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute("DELETE FROM forecasts WHERE forecast_id = 'forecast-1'")

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                """
                INSERT INTO forecasts (
                    forecast_id, instrument_key, horizon_minutes, horizon_basis,
                    boundary_at, issued_at, input_cutoff_provider_ts,
                    model_version, prediction_json
                ) VALUES (
                    'forecast-2', 'NSE_INDEX|Nifty 50', 60, 'trading_minutes',
                    '2026-12-18T03:45:00Z', '2026-12-18T03:45:04Z',
                    '2026-12-18T03:45:00Z', 'model-v2', '{"price": 25001}'
                )
                """
            )

    def test_evaluations_are_append_only(self):
        self.connection.execute(
            """
            INSERT INTO forecast_evaluations (
                evaluation_id, forecast_id, status, evaluated_at,
                outcome_exchange_ts, actual_price, predicted_price,
                absolute_error, direction_correct, is_final
            ) VALUES (
                'evaluation-1', 'forecast-1', 'evaluated',
                '2026-12-18T04:45:00Z', '2026-12-18T04:45:00Z',
                25010, 25000, 10, 1, 1
            )
            """
        )

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                "UPDATE forecast_evaluations SET actual_price = 25020 "
                "WHERE evaluation_id = 'evaluation-1'"
            )

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                "DELETE FROM forecast_evaluations WHERE evaluation_id = 'evaluation-1'"
            )

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                """
                INSERT INTO forecast_evaluations (
                    evaluation_id, forecast_id, status, evaluated_at,
                    outcome_exchange_ts, actual_price, predicted_price,
                    absolute_error, direction_correct, is_final
                ) VALUES (
                    'evaluation-2', 'forecast-1', 'evaluated',
                    '2026-12-18T04:46:00Z', '2026-12-18T04:46:00Z',
                    25010, 25000, 10, 1, 1
                )
                """
            )


if __name__ == "__main__":
    unittest.main()
