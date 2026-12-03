import csv
import psycopg2
from config import DB_CONFIG


csv_file = "data/customer.csv"

conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()

rows_loaded = 0

with open(csv_file, newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        cur.execute(
            """
            INSERT INTO customers
            (
                company_name,
                contact_name,
                email,
                phone,
                address,
                country
            )
            VALUES
            (
                %s, %s, %s, %s, %s, %s
            )
            ON CONFLICT (company_name)
            DO UPDATE SET
                contact_name = EXCLUDED.contact_name,
                email = EXCLUDED.email,
                phone = EXCLUDED.phone,
                address = EXCLUDED.address,
                country = EXCLUDED.country;
            """,
            (
                row["company_name"],
                row["contact_name"],
                row["email"],
                row["phone"],
                row["address"],
                row["country"],
            ),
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

print(f"Loaded {rows_loaded} customers successfully.")