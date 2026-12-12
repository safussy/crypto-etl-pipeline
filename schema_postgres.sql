
-- Current/latest cryptocurrency prices

CREATE TABLE IF NOT EXISTS crypto_prices (
    coin_id TEXT PRIMARY KEY,
    symbol TEXT NOT NULL,
    name TEXT,
    price_usd DOUBLE PRECISION NOT NULL
        CHECK (
            price_usd > 0
            AND price_usd < 'Infinity'::DOUBLE PRECISION
        ),
    market_cap DOUBLE PRECISION,
    market_cap_rank INTEGER,
    total_volume_usd DOUBLE PRECISION,
    price_change_24h_pct DOUBLE PRECISION,
    last_updated_utc TIMESTAMPTZ NOT NULL
);

-- Historical cryptocurrency price snapshots

CREATE TABLE IF NOT EXISTS crypto_price_history (
    snapshot_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,
    coin_id TEXT NOT NULL,
    symbol TEXT NOT NULL,
    name TEXT,
    price_usd DOUBLE PRECISION NOT NULL
        CHECK (
            price_usd > 0
            AND price_usd < 'Infinity'::DOUBLE PRECISION
        ),
    market_cap DOUBLE PRECISION,
    market_cap_rank INTEGER,
    total_volume_usd DOUBLE PRECISION,
    price_change_24h_pct DOUBLE PRECISION,
    last_updated_utc TIMESTAMPTZ NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL,

    UNIQUE (coin_id, recorded_at)
);

-- Index for faster historical queries

CREATE INDEX IF NOT EXISTS idx_history_coin_time
ON crypto_price_history (coin_id, recorded_at);
