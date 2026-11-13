import os
import psycopg
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

def get_connection(database_name: str | None = None):
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=database_name or os.getenv("DB_NAME", "sales_automation"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.environ["DB_PASSWORD"]
    )


class SalesRepository:
    def __init__(self, connection):
        self.connection = connection

    def insert_sales(self, df):
        columns = ["order_id", "date", "product", "amount"]

        data = df[columns].copy()
        data["date"] = pd.to_datetime(data["date"]).dt.date

        data = data.astype(object).where(pd.notna(data), None)

        rows = list(data.itertuples(index=False, name=None))
        with self.connection.transaction():
            with self.connection.cursor() as cur:
                cur.executemany(
                    """
                    INSERT INTO sales (order_id, date, product, amount)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (order_id)
                    DO UPDATE SET
                        date = EXCLUDED.date,
                        product = EXCLUDED.product,
                        amount = EXCLUDED.amount
                    """,
                    rows
                )

    def count_sales(self):

        with self.connection.cursor() as cur:
             cur.execute("SELECT COUNT(*) FROM sales")
             count = cur.fetchone()[0]

        return count
                