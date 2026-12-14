
-- USD/NGN Foreign Exchange Data Pipeline
-- Central exchange-rate observation table

CREATE TABLE IF NOT EXISTS fx_rates (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    source VARCHAR(100) NOT NULL,

    market_type VARCHAR(20) NOT NULL
        CHECK (market_type IN ('official', 'parallel')),

    base_currency CHAR(3) NOT NULL
        CHECK (base_currency ~ '^[A-Z]{3}$'),

    quote_currency CHAR(3) NOT NULL
        CHECK (quote_currency ~ '^[A-Z]{3}$'),

    rate_type VARCHAR(30) NOT NULL,

    rate NUMERIC(18, 6) NOT NULL
        CHECK (rate > 0),

    observation_date DATE NOT NULL,

    source_record_id VARCHAR(100),

    source_url TEXT,

    ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- Ensure rate types are appropriate for each market.
    CHECK (
        (
            market_type = 'official'
            AND rate_type IN (
                'closing',
                'weighted_average',
                'simple_average',
                'highest',
                'lowest'
            )
        )
        OR
        (
            market_type = 'parallel'
            AND rate_type IN ('buy', 'sell')
        )
    )
);


-- Indexes to support historical queries and comparisons.

CREATE INDEX IF NOT EXISTS idx_fx_rates_observation_date
ON fx_rates (observation_date);

CREATE INDEX IF NOT EXISTS idx_fx_rates_market_date
ON fx_rates (market_type, observation_date);

CREATE INDEX IF NOT EXISTS idx_fx_rates_source
ON fx_rates (source);
