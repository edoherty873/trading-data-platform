import psycopg2
from config import WAREHOUSE_DB_CONFIG


conn = None
cur = None
audit_warehouse_run_id = None
total_rows_read = 0
total_rows_inserted = 0
total_rows_updated = 0
total_rows_skipped = 0


try:
    conn = psycopg2.connect(**WAREHOUSE_DB_CONFIG)
    cur = conn.cursor()

    cur.execute(
        """SELECT COUNT(*)
        FROM dw.fact_trades;
        """
    )

    fact_trade_count = cur.fetchone()[0]
    if fact_trade_count == 0:
        load_type = "INITIAL"
    else:
        load_type = "INCREMENTAL"
    cur.execute(
        """
        INSERT INTO audit.etl_runs
        (
        pipeline_name,
        load_type
        ) VALUES (
        %s,
        %s
        ) RETURNING warehouse_run_id
        """,
        (
            'warehouse_fact_trades_load',
            load_type
        )
    )
    audit_warehouse_run_id = cur.fetchone()[0]
    conn.commit()

    cur.execute(
        """
        SELECT COUNT(*)
        FROM staging.trades
        """
    )
    trades_rows_read = cur.fetchone()[0]
    total_rows_read += trades_rows_read

    cur.execute(
        """
        INSERT INTO dw.fact_trades (
            source_trade_id,
            trade_date_key,
            customer_key,
            account_key,
            instrument_key,
            warehouse_run_id,
            source_load_id,
            trade_type,
            quantity,
            unit_price,
            trade_value,
            trade_timestamp,
            source_loaded_at
        )
        SELECT
            t.trade_id,
            dt.date_key,
            c.customer_key,
            a.account_key,
            i.instrument_key,
            %s,
            t.load_id,
            t.trade_type,
            t.quantity,
            t.price,
            t.quantity * t.price,
            t.trade_timestamp,
            t.loaded_at
        FROM staging.trades AS t
        INNER JOIN dw.dim_account AS a
            ON t.account_id = a.account_id
            AND t.trade_timestamp >= a.effective_from
            AND (
                t.trade_timestamp < a.effective_to
                OR a.effective_to IS NULL
            )
        INNER JOIN dw.dim_instrument AS i
            ON t.instrument_id = i.instrument_id
            AND t.trade_timestamp >= i.effective_from
            AND (
                t.trade_timestamp < i.effective_to
                OR i.effective_to IS NULL
            )
        INNER JOIN dw.dim_customer AS c
            ON a.customer_id = c.customer_id
            AND t.trade_timestamp >= c.effective_from
            AND (
                t.trade_timestamp < c.effective_to
                OR c.effective_to IS NULL
            )
        INNER JOIN dw.dim_date AS dt
            ON DATE(t.trade_timestamp) = dt.full_date
        ON CONFLICT (source_trade_id) DO NOTHING;
        """,
        (audit_warehouse_run_id,),
    )

    trade_rows_inserted = cur.rowcount
    total_rows_inserted += trade_rows_inserted

    trade_rows_skipped = trades_rows_read - trade_rows_inserted
    total_rows_skipped += trade_rows_skipped

    #audit final entry

    cur.execute(
        """
        UPDATE audit.etl_runs
        set status = 'SUCCEEDED',
        finished_at = clock_timestamp(),
        rows_read = %s,
        rows_inserted = %s,
        rows_updated = %s,
        rows_skipped = %s
        WHERE warehouse_run_id = %s
        """,
        (
            total_rows_read,
            total_rows_inserted,
            total_rows_updated,
            total_rows_skipped,
            audit_warehouse_run_id,
        )
    )

    conn.commit()

except Exception as error:

    if conn is not None:
        conn.rollback()

    if audit_warehouse_run_id is not None:
        cur.execute(
            """
            UPDATE audit.etl_runs
            SET status = 'FAILED',
            finished_at = clock_timestamp(),
            error_message = %s
            WHERE warehouse_run_id = %s
            """,
            (
                str(error),
                audit_warehouse_run_id
            )
        )
        conn.commit()
    raise


finally:
    if cur is not None:
        cur.close()

    if conn is not None:
        conn.close()