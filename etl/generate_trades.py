import csv
import random
from datetime import datetime, timedelta
import logging
from time import perf_counter
import psycopg2
from config import DB_CONFIG

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)

conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()

def get_instrument_ids(connection) -> list[int]:
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT instrument_id
            FROM instruments
            WHERE is_active = TRUE
            ORDER BY instrument_id;
        """)
        return [row[0] for row in cursor.fetchall()]

instrument_ids = get_instrument_ids(conn)

if not instrument_ids:
    raise ValueError("No active instruments found in the database.")


# lists of accounts/instruments/trade types
account_nos = ["GS-ACC-001", "GS-ACC-002", "JPM-ACC-001"]
trade_types = ["BUY","SELL"]

# open data/trades_large.csv
csv_file = "data/trades.csv"

start = perf_counter()

with open(csv_file, 'w', newline='') as csvfile:
    fieldnames = ['account_no','trade_type','quantity','price','trade_timestamp','load_id','instrument_id']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
# write header
    writer.writeheader()
    #writer.writerow({'first_name': 'Baked', 'last_name': 'Beans'})




# loop 100000 times:
    for i in range(100000):
#   choose random account
        account = random.choice(account_nos)
#   choose random instrument
        instrument_id = random.choice(instrument_ids)
#   choose BUY/SELL
        trade_type = random.choice(trade_types)
#   generate quantity
        quantity = random.randint(1,2000)
#   generate price
        price = round(random.uniform(10,1000),2)
#   generate timestamp
        trade_timestamp = datetime.now() + timedelta(seconds=i)
#   write row
        writer.writerow({'account_no' : account,
                        'trade_type' : trade_type ,
                        'quantity' : quantity ,
                        'price' : price,
                        'trade_timestamp' : trade_timestamp ,
                        'load_id' : 1003,
                        'instrument_id' : instrument_id})

end = perf_counter()

logger.info("Generated 100,000 trades")
logger.info(f"Generation completed in {end - start:.2f} seconds")