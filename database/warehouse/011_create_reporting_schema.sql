CREATE SCHEMA IF NOT EXISTS reporting;

CREATE OR REPLACE VIEW reporting.dim_customer AS
SELECT
    customer_key,
    customer_id,
    company_name,
    country,
    is_active,
    customer_created_at,
    effective_from,
    effective_to,
    is_current
FROM dw.dim_customer;

CREATE OR REPLACE VIEW reporting.dim_account AS
SELECT
    account_key,
	account_id,
	customer_id,
	account_no,
	account_type,
	currency,
	is_active,
	account_created_at,
	effective_from,
	effective_to,
	is_current
FROM dw.dim_account;

CREATE OR REPLACE VIEW reporting.dim_date AS
SELECT
    date_key,
	full_date,
	day_of_week_number,
	day_name,
	day_of_month,
	day_of_year,
	week_of_year,
	month_number,
	month_name,
	quarter_number,
	year_number,
	is_weekend
FROM dw.dim_date;

CREATE OR REPLACE VIEW reporting.dim_instrument AS
SELECT
    instrument_key,
    instrument_id,
    ticker,
    instrument_name,
    instrument_type,
    sector,
    exchange,
    currency,
    is_active,
    instrument_created_at,
    effective_from,
    effective_to,
    is_current
FROM dw.dim_instrument;

CREATE OR REPLACE VIEW reporting.fact_trades AS
SELECT
    fact_trade_key,
	source_trade_id,
	trade_date_key,
	customer_key,
	account_key,
	instrument_key,
	trade_type,
	quantity,
	unit_price,
	trade_value,
	trade_timestamp,
	CASE
        WHEN trade_type = 'BUY' THEN quantity
        ELSE quantity * -1
    END AS signed_quantity,
	CASE
        WHEN trade_type = 'BUY' THEN trade_value
        ELSE trade_value * -1
    END AS signed_trade_value

FROM dw.fact_trades;

CREATE OR REPLACE VIEW reporting.trade_details AS
SELECT
    f.fact_trade_key,
    f.source_trade_id,
    f.trade_timestamp,
    f.trade_type,
    f.quantity,
    f.unit_price,
    f.trade_value,
    f.signed_quantity,
    f.signed_trade_value,

    d.full_date,
    d.day_name,
    d.month_name,
    d.quarter_number,
    d.year_number,

    c.customer_id,
    c.company_name,
    c.country,

    a.account_id,
    a.account_no,
    a.account_type,
    a.currency AS account_currency,

    i.instrument_id,
    i.ticker,
    i.instrument_name,
    i.instrument_type,
    i.sector,
    i.exchange,
    i.currency AS trade_currency
FROM reporting.fact_trades as f
LEFT JOIN reporting.dim_date as d
ON f.trade_date_key = d.date_key
LEFT JOIN reporting.dim_customer as c
ON f.customer_key = c.customer_key
LEFT JOIN reporting.dim_account as a
ON f.account_key = a.account_key
LEFT JOIN reporting.dim_instrument as i
ON f.instrument_key = i.instrument_key;
