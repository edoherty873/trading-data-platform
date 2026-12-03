import psycopg2
import logging
from config import DB_CONFIG
from time import perf_counter
from pathlib import Path

csv_file = str(Path(__file__).resolve().parents[1] / "data" / "trades.csv")
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)
logger = logging.getLogger(__name__)

start = perf_counter()

conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()
run_id = None
rows_read = 0
rows_loaded = 0

try:

    cur.execute(
        """
        INSERT INTO etl_runs
        (
        pipeline_name,
        source_file
        )
        VALUES
        (
        %s,
        %s
        )
        RETURNING run_id
        """,
        (
        'load_trades_staging',
        csv_file
        )

    )
    run_id = cur.fetchone()[0]

    conn.commit()
    cur.execute("TRUNCATE TABLE staging_trades;")

    with open(csv_file, "r", newline="") as file:
        cur.copy_expert(
            """
            COPY staging_trades
            (
                account_no,
                trade_type,
                quantity,
                price,
                trade_timestamp,
                load_id,
                instrument_id
            )
            FROM STDIN
            WITH (
                FORMAT csv,
                HEADER true
            );
            """,
            file
        )
        cur.execute(
            """
            SELECT COUNT(*)
            FROM staging_trades
            """
        )
        rows_read = cur.fetchone()[0]

    cur.execute(
        """
        UPDATE etl_runs
        SET status = 'STAGED',
        rows_read = %s
        WHERE run_id = %s
        """,
        (
            rows_read,
            run_id,
        )
    )
    conn.commit()

    cur.execute(
        """
        INSERT INTO trades
        (
            account_id,
            trade_type,
            quantity,
            price,
            trade_timestamp,
            load_id,
            instrument_id
        )
        SELECT
            a.account_id,
            s.trade_type,
            s.quantity,
            s.price,
            s.trade_timestamp,
            s.load_id,
            s.instrument_id
        FROM staging_trades s
        JOIN accounts a
            ON s.account_no = a.account_no
        ON CONFLICT (account_id, trade_timestamp, instrument_id)
        DO UPDATE SET
            trade_type = EXCLUDED.trade_type,
            quantity = EXCLUDED.quantity,
            price = EXCLUDED.price,
            load_id = EXCLUDED.load_id;
        """
    )
    rows_loaded = cur.rowcount
    cur.execute(
        """
        UPDATE etl_runs
        SET finished_at = CURRENT_TIMESTAMP,
        status = 'SUCCESS',
        rows_loaded = %s,
        rows_skipped = %s
        WHERE run_id = %s
        """,
        (
        rows_loaded,
        (rows_read - rows_loaded),
        run_id
        )
    )
    conn.commit()

except Exception as e:
    conn.rollback()
    if run_id is not None:
        cur.execute(
            """
            UPDATE etl_runs
            SET status = 'FAILED',
            finished_at = CURRENT_TIMESTAMP,
            error_message = %s
            WHERE run_id = %s
            """,
            (
                str(e),
                run_id,
            )
        )
        conn.commit()
    logger.exception("Staging trade load failed")
    raise

finally:
    cur.close()
    conn.close()

end = perf_counter()
logger.info(f"Staging trade load complete in {end - start:.2f} seconds")
