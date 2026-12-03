create table staging_trades (
account_no varchar(30),
trade_type varchar(10),
quantity INTEGER,
price NUMERIC(12,2),
trade_timestamp TIMESTAMP,
load_id INTEGER,
instrument_id INTEGER
);
