
CREATE INDEX idx_fact_trades_trade_date_key
ON dw.fact_trades (
    trade_date_key
);
CREATE INDEX idx_fact_trades_customer_key
ON dw.fact_trades (
    customer_key
);
CREATE INDEX idx_fact_trades_account_key
ON dw.fact_trades (
    account_key
);
CREATE INDEX idx_fact_trades_instrument_key
ON dw.fact_trades (
    instrument_key
);
CREATE INDEX idx_fact_trades_warehouse_run_id
ON dw.fact_trades (
    warehouse_run_id
);
CREATE INDEX idx_fact_trades_source_load_id
ON dw.fact_trades (
    source_load_id
);
