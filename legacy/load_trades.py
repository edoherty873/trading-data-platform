import csv
import psycopg2
from datetime import datetime
from config import DB_CONFIG
import logging
from time import perf_counter
rows_read = 0
rows_loaded = 0
rows_skipped = 0
rows_missing_accounts = 0

#csv_file = "data/trades.csv"
csv_file = "data/test_data/trades_large.csv"

conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)
logger = logging.getLogger(__name__)

account_lookup = {
    "GS-ACC-001": 1,
    "GS-ACC-002": 3,
    "JPM-ACC-001": 6
}
BATCH_SIZE = 50000
trade_batch = []

insert_sql = (
"""INSERT INTO trades (
account_id,
instrument,
trade_type,
quantity,
price,
trade_timestamp,
load_id
) VALUES (%s,%s,%s,%s,%s,%s,%s)
ON CONFLICT(account_id, trade_timestamp, instrument)
DO UPDATE SET
    trade_type = EXCLUDED.trade_type,
    quantity = EXCLUDED.quantity,
    price = EXCLUDED.price,
    load_id = EXCLUDED.load_id;

""")
                   
start = perf_counter()

with open(csv_file,newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        rows_read += 1
        errors = []
        # Validate trade type

        if not row["trade_type"] in ("BUY", "SELL"):
            errors.append("Trade type not valid")
            
        
        # Validate quantity
        try:
            quantity = int(row["quantity"])
            if quantity <= 0:
                errors.append("Quantity is not valid")
        except ValueError:
            errors.append("Quantity is not a number")

        # Validate price
        try:
            price = float(row["price"])
            if price <= 0:
                errors.append("Price is not valid")
        except ValueError:
            errors.append("Price is not a number")
         # Validate instrument
        
        if row["instrument"].strip() == "":
            errors.append("Instrument is not valid")
            
        # Validate timestamp

        try:
            datetime.fromisoformat(row["trade_timestamp"])
        except ValueError:
            errors.append("Timestamp is not valid")
        
        # Skip trade if failed
        if errors:
            error_word = "errors" if len(errors) > 1 else "error"
            logger.warning(f"row {rows_read} skipped ({len(errors)} validation {error_word}):")
            for error in errors:
                logger.warning(f"-- {error}")
            rows_skipped += 1
            continue


        if row["account_no"] in account_lookup:
            account_id = account_lookup.get(row["account_no"])
        else:
            logger.warning(f"row {rows_read} skipped (1 validation errors):\n [no account_id found for {row['account_no']}]")
            rows_skipped += 1
            rows_missing_accounts += 1
            continue
       
       
        trade_batch.append(
            (account_id,
             row["instrument"],
             row["trade_type"],
             quantity,
             price,
             row["trade_timestamp"],
             row["load_id"]
             )
        )
        if len(trade_batch) >= BATCH_SIZE:
            cur.executemany(insert_sql,trade_batch)
            conn.commit()
            rows_loaded += len(trade_batch)
            logger.info(f"Committed {rows_loaded} rows")
            trade_batch = []
if trade_batch:
    cur.executemany(insert_sql,trade_batch)
    conn.commit()
    rows_loaded += len(trade_batch)
    logger.info(f"Committed {rows_loaded} rows")
    trade_batch = []

# try: 
#     conn.commit()
# except Exception as e:
#     conn.rollback()
#     logger.error(e)
# finally:
cur.close()
conn.close()
end = perf_counter()

logger.info(f"Rows in CSV: {rows_read}")
logger.info(f"Rows Processed Successfully: {rows_loaded}")
logger.info(f"Rows Skipped: {rows_skipped}")
logger.info(f"Missing Accounts: {rows_missing_accounts}")
logger.info(f"load complete, load took {end - start:.2f} seconds")