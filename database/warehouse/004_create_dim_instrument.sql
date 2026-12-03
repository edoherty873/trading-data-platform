CREATE TABLE dw.dim_instrument (
    instrument_key	INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    instrument_id	INTEGER NOT NULL,
    ticker	VARCHAR(30) NOT NULL,
    instrument_name	VARCHAR(100) NOT NULL,
    instrument_type	VARCHAR(30) NOT NULL,
    sector	VARCHAR(50) NOT NULL,
    exchange	VARCHAR(30) NOT NULL,
    currency	VARCHAR(3) NOT NULL,
    is_active	BOOLEAN NOT NULL,
    dw_loaded_at	TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    effective_from	TIMESTAMP  NOT NULL,
    effective_to	TIMESTAMP,
    is_current	BOOLEAN NOT NULL,
    instrument_created_at TIMESTAMP
);

CREATE UNIQUE INDEX uq_dim_instrument_current
    ON dw.dim_instrument (instrument_id)
    WHERE is_current = TRUE;