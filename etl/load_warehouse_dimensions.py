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
        FROM dw.dim_customer;
        """
    )

    dim_customer_count = cur.fetchone()[0]
    if dim_customer_count == 0:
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
            'warehouse_dimensions_load',
            load_type
        )
    )
    audit_warehouse_run_id = cur.fetchone()[0]
    conn.commit()

    # Customers load

    cur.execute(
        """SELECT COUNT(*)
        FROM staging.customers;"""
    )
    customer_rows_read = cur.fetchone()[0]

    cur.execute(
        """UPDATE dw.dim_customer as d
        SET is_current = FALSE,
        effective_to = CURRENT_TIMESTAMP
        FROM staging.customers as s
        WHERE d.customer_id = s.customer_id
        AND d.is_current = TRUE
        AND (
            d.company_name IS DISTINCT FROM s.company_name
            OR d.country IS DISTINCT FROM s.country
            OR d.is_active IS DISTINCT FROM s.is_active
        )
        """
    )
    customer_rows_updated = cur.rowcount
    total_rows_updated += customer_rows_updated


    cur.execute(
        """
        INSERT INTO dw.dim_customer (
        customer_id,
        company_name,
        country,
        is_active,
        customer_created_at,
        effective_from,
        effective_to,
        is_current
    )
        SELECT
        s.customer_id,
        s.company_name,
        s.country,
        s.is_active,
        s.created_at,
        CASE
            WHEN NOT EXISTS (
                SELECT 1
                FROM dw.dim_customer
            )
                THEN TIMESTAMP '1900-01-01'
            WHEN NOT EXISTS (
                SELECT 1
                FROM dw.dim_customer as history
                where history.customer_id = s.customer_id
            )
                THEN s.created_at
            ELSE CURRENT_TIMESTAMP
        END,
        NULL,
        TRUE
    FROM staging.customers AS s
    LEFT JOIN dw.dim_customer AS d
        ON d.customer_id = s.customer_id
        AND d.is_current = TRUE
    WHERE d.customer_key IS NULL;
        """
    )

    customer_rows_inserted = cur.rowcount
    total_rows_read += customer_rows_read
    total_rows_inserted += customer_rows_inserted

    customer_rows_skipped = customer_rows_read - customer_rows_inserted
    total_rows_skipped += customer_rows_skipped

    if customer_rows_read != customer_rows_inserted + customer_rows_skipped:
            raise RuntimeError(
                f"Customer load reconciliation failed: "
                f"{customer_rows_read} rows read, "
                f"{customer_rows_inserted} rows inserted"
            )

    # Accounts load

    cur.execute("""
    SELECT COUNT(*) from staging.accounts;
    """)
    account_rows_read = cur.fetchone()[0]

    cur.execute(
        """
        UPDATE dw.dim_account as d
        SET is_current = FALSE,
        effective_to = CURRENT_TIMESTAMP
        FROM staging.accounts as s
        WHERE d.account_id = s.account_id
        AND d.is_current = TRUE
        AND (
            d.customer_id IS DISTINCT FROM s.customer_id
            OR d.account_no IS DISTINCT FROM s.account_no
            OR d.account_type IS DISTINCT FROM s.account_type
            OR d.currency IS DISTINCT FROM s.currency
            OR d.is_active IS DISTINCT FROM s.is_active)
        """
    )

    account_rows_updated = cur.rowcount
    total_rows_updated += account_rows_updated

    cur.execute("""
        INSERT INTO dw.dim_account(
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
            )
        SELECT
            s.account_id,
            s.customer_id,
            s.account_no,
            s.account_type,
            s.currency,
            s.is_active,
            s.created_at,
            CASE
                WHEN NOT EXISTS (
                    SELECT 1
                    FROM dw.dim_account
                )
                    THEN TIMESTAMP '1900-01-01'
                WHEN NOT EXISTS (
                    SELECT 1
                    FROM dw.dim_account as history
                    where history.account_id = s.account_id
                )
                    THEN s.created_at
                ELSE CURRENT_TIMESTAMP
            END,
            NULL,
            TRUE
        FROM staging.accounts as s
        LEFT JOIN dw.dim_account as d
            ON s.account_id = d.account_id
            AND d.is_current = TRUE
        WHERE d.account_key IS NULL;
        """)

    account_rows_inserted = cur.rowcount
    total_rows_read += account_rows_read
    total_rows_inserted += account_rows_inserted

    account_rows_skipped = account_rows_read - account_rows_inserted
    total_rows_skipped += account_rows_skipped

    if account_rows_read != account_rows_inserted + account_rows_skipped:
        raise RuntimeError(
            f"Account load reconciliation failed: "
            f"{account_rows_read} rows read, "
            f"{account_rows_inserted} rows inserted"
            )



    # Instrument load

    cur.execute("""
    SELECT COUNT(*) from staging.instruments;
    """)
    instrument_rows_read = cur.fetchone()[0]

    cur.execute(
        """
        UPDATE dw.dim_instrument as d
        SET is_current = FALSE,
        effective_to = CURRENT_TIMESTAMP
        FROM staging.instruments as s
        WHERE d.instrument_id = s.instrument_id
        AND d.is_current = TRUE
        AND (
            d.ticker IS DISTINCT FROM s.ticker
            OR d.instrument_name IS DISTINCT FROM s.instrument_name
            OR d.instrument_type IS DISTINCT FROM s.instrument_type
            OR d.sector IS DISTINCT FROM s.sector
            OR d.exchange IS DISTINCT FROM s.exchange
            OR d.currency IS DISTINCT FROM s.currency
            OR d.is_active IS DISTINCT FROM s.is_active)
        """
    )

    instrument_rows_updated = cur.rowcount
    total_rows_updated += instrument_rows_updated

    cur.execute("""
        INSERT INTO dw.dim_instrument(
            instrument_id,
            ticker,
            instrument_name,
            instrument_type,
            sector,
            exchange,
            currency,
            is_active,
            effective_from,
            effective_to,
            is_current,
            instrument_created_at
            )
        SELECT
            s.instrument_id,
            s.ticker,
            s.instrument_name,
            s.instrument_type,
            s.sector,
            s.exchange,
            s.currency,
            s.is_active,
            CASE
                WHEN NOT EXISTS (
                    SELECT 1
                    FROM dw.dim_instrument
                )
                    THEN TIMESTAMP '1900-01-01'
                WHEN NOT EXISTS (
                    SELECT 1
                    FROM dw.dim_instrument as history
                    where history.instrument_id = s.instrument_id
                )
                    THEN s.created_at
                ELSE CURRENT_TIMESTAMP
            END,
            NULL,
            TRUE,
            s.created_at
        FROM staging.instruments as s
        LEFT JOIN dw.dim_instrument as d
            ON s.instrument_id = d.instrument_id
            AND d.is_current = TRUE
        WHERE d.instrument_key IS NULL;
        """)

    instrument_rows_inserted = cur.rowcount
    total_rows_read += instrument_rows_read
    total_rows_inserted += instrument_rows_inserted

    instrument_rows_skipped = instrument_rows_read - instrument_rows_inserted
    total_rows_skipped += instrument_rows_skipped

    if instrument_rows_read != instrument_rows_inserted + instrument_rows_skipped:
        raise RuntimeError(
            f"Instrument load reconciliation failed: "
            f"{instrument_rows_read} rows read, "
            f"{instrument_rows_inserted} rows inserted"
            )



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