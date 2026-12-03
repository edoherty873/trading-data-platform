import psycopg2
from config import DB_CONFIG, WAREHOUSE_DB_CONFIG
from psycopg2.extras import execute_values

op_conn = None
op_cur = None
war_conn = None
war_cur = None
audit_warehouse_run_id = None
total_rows_read = 0
total_rows_inserted = 0

try:
    op_conn = psycopg2.connect(**DB_CONFIG)
    op_cur = op_conn.cursor()
    war_conn = psycopg2.connect(**WAREHOUSE_DB_CONFIG)
    war_cur = war_conn.cursor()

    war_cur.execute(
        """SELECT COALESCE(MAX(source_trade_id), 0)
        FROM dw.fact_trades;
        """
    )

    last_loaded_trade_id = war_cur.fetchone()[0]
    if last_loaded_trade_id == 0:
        load_type = "INITIAL"
    else:
        load_type = "INCREMENTAL"

    #print(last_loaded_trade_id)
    #print(load_type)

    war_cur.execute(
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
            'warehouse_staging_load',
            load_type
        )
    )
    audit_warehouse_run_id = war_cur.fetchone()[0]
    war_conn.commit()
    #print(audit_warehouse_run_id)
    # Customers staging
    op_cur.execute(
        """
        SELECT customer_id, company_name, country, is_active, created_at
        FROM public.customers
        """
    )
    customer_rows = op_cur.fetchall()

    war_cur.execute(
        """
        TRUNCATE staging.customers;
        """
        )

    execute_values(war_cur,
        """
        INSERT INTO staging.customers(
        customer_id,
        company_name,
        country,
        is_active,
        created_at,
        warehouse_run_id
        ) VALUES %s
        ;
        """, (
            customer_row + (audit_warehouse_run_id,)
            for customer_row in customer_rows
        )
    )

    customer_rows_read = len(customer_rows)

    war_cur.execute(
        """
        SELECT COUNT(*)
        FROM staging.customers
        WHERE warehouse_run_id = %s;
        """,
        (audit_warehouse_run_id,),
    )

    customer_rows_inserted = war_cur.fetchone()[0]

    if customer_rows_read != customer_rows_inserted:
        raise RuntimeError(
            f"Customer staging reconciliation failed: "
            f"{customer_rows_read} rows read, "
            f"{customer_rows_inserted} rows inserted"
        )

    total_rows_read += customer_rows_read
    total_rows_inserted += customer_rows_inserted

    # Accounts staging
    op_cur.execute(
            """
            SELECT
            account_id,
            customer_id,
            account_no,
            account_type,
            currency,
            is_active,
            created_at
            FROM public.accounts
            """
        )
    account_rows = op_cur.fetchall()

    war_cur.execute(
        """
        TRUNCATE staging.accounts;
        """
        )

    execute_values(war_cur,
        """
        INSERT INTO staging.accounts(
        account_id,
        customer_id,
        account_no,
        account_type,
        currency,
        is_active,
        created_at,
        warehouse_run_id
        ) VALUES %s
        ;
        """, (
            account_row + (audit_warehouse_run_id,)
            for account_row in account_rows
        )
    )
    account_rows_read = len(account_rows)

    war_cur.execute(
        """
        SELECT COUNT(*)
        FROM staging.accounts
        WHERE warehouse_run_id = %s;
        """,
        (audit_warehouse_run_id,),
    )

    account_rows_inserted = war_cur.fetchone()[0]

    if account_rows_read != account_rows_inserted:
        raise RuntimeError(
            f"Account staging reconciliation failed: "
            f"{account_rows_read} rows read, "
            f"{account_rows_inserted} rows inserted"
        )

    total_rows_read += account_rows_read
    total_rows_inserted += account_rows_inserted

    # Instrument staging

    op_cur.execute(
            """
            SELECT
            instrument_id,
            ticker,
            instrument_name,
            instrument_type,
            sector,
            exchange,
            currency,
            is_active,
            created_at
            FROM public.instruments
            """
        )
    instrument_rows = op_cur.fetchall()

    war_cur.execute(
        """
        TRUNCATE staging.instruments;
        """
        )

    execute_values(war_cur,
        """
        INSERT INTO staging.instruments(
        instrument_id,
        ticker,
        instrument_name,
        instrument_type,
        sector,
        exchange,
        currency,
        is_active,
        created_at,
        warehouse_run_id
        ) VALUES %s
        ;
        """, (
            instrument_row + (audit_warehouse_run_id,)
            for instrument_row in instrument_rows
        )
    )
    instrument_rows_read = len(instrument_rows)

    war_cur.execute(
        """
        SELECT COUNT(*)
        FROM staging.instruments
        WHERE warehouse_run_id = %s;
        """,
        (audit_warehouse_run_id,),
    )

    instrument_rows_inserted = war_cur.fetchone()[0]

    if instrument_rows_read != instrument_rows_inserted:
        raise RuntimeError(
            f"Instrument staging reconciliation failed: "
            f"{instrument_rows_read} rows read, "
            f"{instrument_rows_inserted} rows inserted"
        )

    total_rows_read += instrument_rows_read
    total_rows_inserted += instrument_rows_inserted

    # Trades staging

    op_cur.execute(
            """
            SELECT
            trade_id,
            account_id,
            instrument_id,
            trade_type,
            quantity,
            price,
            trade_timestamp,
            load_id,
            loaded_at
            FROM public.trades
            WHERE trade_id > %s
            ORDER BY trade_id;
            """ , (
                last_loaded_trade_id,
            )
        )
    trade_rows = op_cur.fetchall()

    war_cur.execute(
        """
        TRUNCATE staging.trades;
        """
        )

    execute_values(war_cur,
        """
        INSERT INTO staging.trades(
        trade_id,
        account_id,
        instrument_id,
        trade_type,
        quantity,
        price,
        trade_timestamp,
        load_id,
        loaded_at,
        warehouse_run_id
        ) VALUES %s
        ;
        """, (
            trade_row + (audit_warehouse_run_id,)
            for trade_row in trade_rows
        )
    )
    trade_rows_read = len(trade_rows)

    war_cur.execute(
        """
        SELECT COUNT(*)
        FROM staging.trades
        WHERE warehouse_run_id = %s;
        """,
        (audit_warehouse_run_id,),
    )

    trade_rows_inserted = war_cur.fetchone()[0]

    if trade_rows_read != trade_rows_inserted:
        raise RuntimeError(
            f"Trade staging reconciliation failed: "
            f"{trade_rows_read} rows read, "
            f"{trade_rows_inserted} rows inserted"
        )

    total_rows_read += trade_rows_read
    total_rows_inserted += trade_rows_inserted

    #audit final entry

    war_cur.execute(
        """
        UPDATE audit.etl_runs
        set status = 'SUCCEEDED',
        finished_at = clock_timestamp(),
        rows_read = %s,
        rows_inserted = %s
        WHERE warehouse_run_id = %s
        """,
        (
            total_rows_read,
            total_rows_inserted,
            audit_warehouse_run_id,
        )
    )
    war_conn.commit()

except Exception as error:

    if war_conn is not None:
        war_conn.rollback()

    if audit_warehouse_run_id is not None:
        war_cur.execute(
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
        war_conn.commit()
    raise


finally:
    if op_cur is not None:
        op_cur.close()

    if war_cur is not None:
        war_cur.close()

    if op_conn is not None:
        op_conn.close()

    if war_conn is not None:
        war_conn.close()