CREATE TABLE staging.customers (

    customer_id INTEGER,
    company_name VARCHAR(100),
    country VARCHAR(50),
    is_active BOOLEAN,
    created_at TIMESTAMP,
    warehouse_run_id BIGINT NOT NULL,
    extracted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP

);

CREATE TABLE staging.accounts (

    account_id INTEGER,
    customer_id INTEGER,
    account_no VARCHAR(30),
    account_type VARCHAR(30),
    currency VARCHAR(3),
    is_active BOOLEAN,
    created_at TIMESTAMP,
    warehouse_run_id BIGINT NOT NULL,
    extracted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP

);

CREATE TABLE staging.instruments (

    instrument_id INTEGER,
    ticker VARCHAR(30),
    instrument_name VARCHAR(100),
    instrument_type VARCHAR(30),
    sector VARCHAR(50),
    exchange VARCHAR(30),
    currency VARCHAR(3),
    is_active BOOLEAN,
    warehouse_run_id BIGINT NOT NULL,
    extracted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP,

);

CREATE TABLE staging.trades (

    trade_id INTEGER,
    account_id INTEGER,
    instrument_id INTEGER,
    trade_type VARCHAR(10),
    quantity INTEGER,
    price NUMERIC(12,2),
    trade_timestamp TIMESTAMP,
    load_id INTEGER,
    loaded_at TIMESTAMP,
    warehouse_run_id BIGINT NOT NULL,
    extracted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP

);