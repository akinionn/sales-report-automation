from database import SalesRepository
from psycopg.errors import NotNullViolation
import pandas as pd
import pytest


def test_insert_sales(db_connection):
    df = pd.DataFrame({
        'order_id': [1, 2],
        'date': ['2026-11-09', '2026-04-08'],
        'product': ['Laptop', 'Keyboard'],
        'amount': [100000, 10000]
    })

    sr = SalesRepository(db_connection)

    sr.insert_sales(df)

    assert sr.count_sales() == 2

def test_upsert_idempotency(db_connection):
    df = pd.DataFrame({
        'order_id': [1, 2, 3],
        'date': ['2026-10-19', '2026-12-18', '2026-06-08'],
        'product': ['Headsound', 'Mouse', 'Phone'],
        'amount': [5000, 3000, 18000]
    })

    sr = SalesRepository(db_connection)

    sr.insert_sales(df)

    sr.insert_sales(df)

    assert sr.count_sales() == 3

def test_upsert_update(db_connection):
    df_1 = pd.DataFrame({
            'order_id': [100],
            'date': ['2026-10-19'],
            'product': ['Headsound'],
            'amount': [5000]
        })

    df_2 = pd.DataFrame({
            'order_id': [100],
            'date': ['2026-10-19'],
            'product': ['Headsound'],
            'amount': [7500]
        })
    
    sr = SalesRepository(db_connection)

    sr.insert_sales(df_1)

    sr.insert_sales(df_2)

    assert sr.count_sales() == 1

def test_atomicity(db_connection):
    df = pd.DataFrame({
        "order_id": [201, 202, 203],
        "date": ['2026-11-09', '2026-04-08', '2026-10-09'],
        "product": ["Laptop", "Mouse", "Keyboard"],
        "amount": [50000, 1500, None]
    })

    sr = SalesRepository(db_connection)

    with pytest.raises(NotNullViolation):
        sr.insert_sales(df)

    with db_connection.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM sales")
        count = cur.fetchone()[0]

    assert count == 0

    