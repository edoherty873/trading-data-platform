CREATE TABLE dw.fact_trades (
    fact_trade_key	BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_trade_id	INTEGER NOT NULL,
    trade_date_key	INTEGER NOT NULL,
    customer_key	INTEGER NOT NULL,
    account_key	INTEGER NOT NULL,
    instrument_key	INTEGER NOT NULL,
    warehouse_run_id	BIGINT NOT NULL,
    source_load_id	INTEGER,
    trade_type	VARCHAR(10) NOT NULL,
    quantity	INTEGER NOT NULL,
    unit_price	NUMERIC(12,2) NOT NULL,
    trade_value	NUMERIC(22,2) NOT NULL,
    trade_timestamp	TIMESTAMP NOT NULL,
    source_loaded_at	TIMESTAMP NOT NULL,
    dw_loaded_at	TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_fact_trades_source_trade
        UNIQUE(source_trade_id),

    CONSTRAINT fk_fact_trades_date
        FOREIGN KEY (trade_date_key)
        REFERENCES dw.dim_date(date_key),

    CONSTRAINT fk_fact_trades_customer
        FOREIGN KEY (customer_key)
        REFERENCES dw.dim_customer(customer_key),

    CONSTRAINT fk_fact_trades_account
        FOREIGN KEY (account_key)
        REFERENCES dw.dim_account(account_key),

    CONSTRAINT fk_fact_trades_instrument
        FOREIGN KEY (instrument_key)
        REFERENCES dw.dim_instrument(instrument_key),

    CONSTRAINT fk_fact_trades_warehouse_run
        FOREIGN KEY (warehouse_run_id)
        REFERENCES audit.etl_runs(warehouse_run_id),

    CONSTRAINT chk_fact_trades_values
        CHECK (
            (trade_type IN ('BUY','SELL'))
            AND (quantity > 0)
            AND (unit_price > 0)
            AND (trade_value > 0)
            AND (trade_value = (quantity * unit_price))
        )
);