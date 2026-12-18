CREATE TABLE IF NOT EXISTS ingestion_runs (
    run_id TEXT PRIMARY KEY,
    scheduled_at TEXT NOT NULL,
    started_at TEXT NOT NULL,
    completed_at TEXT,
    status TEXT NOT NULL CHECK (status IN ('running', 'succeeded', 'partial', 'failed')),
    error_code TEXT,
    records_received INTEGER NOT NULL DEFAULT 0 CHECK (records_received >= 0),
    records_written INTEGER NOT NULL DEFAULT 0 CHECK (records_written >= 0)
);

CREATE TABLE IF NOT EXISTS instruments (
    instrument_key TEXT PRIMARY KEY,
    symbol TEXT NOT NULL,
    exchange TEXT NOT NULL,
    instrument_type TEXT NOT NULL,
    source_updated_at TEXT NOT NULL,
    refreshed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS market_observations (
    observation_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES ingestion_runs(run_id),
    instrument_key TEXT NOT NULL,
    symbol TEXT NOT NULL,
    exchange TEXT NOT NULL,
    observation_type TEXT NOT NULL CHECK (
        observation_type IN ('quote', 'candle', 'option_chain', 'news')
    ),
    exchange_ts TEXT,
    provider_ts TEXT,
    received_at TEXT NOT NULL,
    freshness_ms INTEGER CHECK (freshness_ms IS NULL OR freshness_ms >= 0),
    open REAL,
    high REAL,
    low REAL,
    close REAL,
    volume REAL,
    payload_json TEXT,
    CHECK (low IS NULL OR high IS NULL OR low <= high),
    CHECK (close IS NULL OR close > 0),
    CHECK (open IS NULL OR open > 0)
);

CREATE INDEX IF NOT EXISTS observations_instrument_time
    ON market_observations (instrument_key, exchange_ts);

CREATE INDEX IF NOT EXISTS observations_received_time
    ON market_observations (received_at);

CREATE TABLE IF NOT EXISTS forecasts (
    forecast_id TEXT PRIMARY KEY,
    instrument_key TEXT NOT NULL,
    horizon_minutes INTEGER NOT NULL CHECK (horizon_minutes > 0),
    horizon_basis TEXT NOT NULL CHECK (horizon_basis IN ('trading_minutes', 'calendar_minutes')),
    boundary_at TEXT NOT NULL,
    issued_at TEXT NOT NULL,
    input_cutoff_provider_ts TEXT NOT NULL,
    model_version TEXT NOT NULL,
    prediction_json TEXT NOT NULL,
    UNIQUE (instrument_key, horizon_minutes, boundary_at)
);

CREATE TRIGGER IF NOT EXISTS forecasts_are_immutable_update
BEFORE UPDATE ON forecasts
BEGIN
    SELECT RAISE(ABORT, 'forecasts are immutable');
END;

CREATE TRIGGER IF NOT EXISTS forecasts_are_immutable_delete
BEFORE DELETE ON forecasts
BEGIN
    SELECT RAISE(ABORT, 'forecasts are immutable');
END;

CREATE TABLE IF NOT EXISTS forecast_evaluations (
    evaluation_id TEXT PRIMARY KEY,
    forecast_id TEXT NOT NULL REFERENCES forecasts(forecast_id),
    status TEXT NOT NULL CHECK (status IN ('evaluated', 'unavailable')),
    evaluated_at TEXT NOT NULL,
    outcome_exchange_ts TEXT,
    actual_price REAL,
    predicted_price REAL,
    absolute_error REAL,
    direction_correct INTEGER CHECK (direction_correct IN (0, 1) OR direction_correct IS NULL),
    unavailable_reason TEXT,
    is_final INTEGER NOT NULL DEFAULT 0 CHECK (is_final IN (0, 1)),
    CHECK (
        (status = 'evaluated' AND outcome_exchange_ts IS NOT NULL
            AND actual_price > 0 AND predicted_price > 0)
        OR
        (status = 'unavailable' AND actual_price IS NULL
            AND unavailable_reason IS NOT NULL)
    )
);

CREATE UNIQUE INDEX IF NOT EXISTS one_final_evaluation_per_forecast
    ON forecast_evaluations (forecast_id)
    WHERE is_final = 1;

CREATE INDEX IF NOT EXISTS evaluations_forecast_time
    ON forecast_evaluations (forecast_id, evaluated_at);

CREATE TRIGGER IF NOT EXISTS evaluations_are_immutable_update
BEFORE UPDATE ON forecast_evaluations
BEGIN
    SELECT RAISE(ABORT, 'forecast evaluations are append-only');
END;

CREATE TRIGGER IF NOT EXISTS evaluations_are_immutable_delete
BEFORE DELETE ON forecast_evaluations
BEGIN
    SELECT RAISE(ABORT, 'forecast evaluations are append-only');
END;
