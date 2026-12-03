CREATE UNIQUE INDEX uq_trades_account_time_instrument
ON public.trades (
    account_id,
    trade_timestamp,
    instrument_id
);