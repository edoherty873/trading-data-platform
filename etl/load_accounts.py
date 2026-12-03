import csv
import psycopg2
from config import DB_CONFIG


csv_file = "data/accounts.csv"

conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()

rows_loaded = 0

with open(csv_file, newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        cur.execute(
            """
            SELECT customer_id
            FROM customers
            WHERE company_name = %s
            """,
            (row["company_name"],)
        )
        result = cur.fetchone()

        if result is None:
            print(f"Customer not found: {row['company_name']}")
            continue

        customer_id = result[0]

        cur.execute(
            """
            INSERT INTO accounts
            (
                customer_id,
                account_no,
                account_type,
                currency
            )
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (account_no)
            DO UPDATE SET
                account_type = EXCLUDED.account_type,
                currency = EXCLUDED.currency;
            """,
            (
                customer_id,
                row["account_no"],
                row["account_type"],
                row["currency"],
            )
        )

        rows_loaded += 1

    try:
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(e)
    finally:
        cur.close()
        conn.close()

    print(f"Loaded {rows_loaded} accounts successfully.")
