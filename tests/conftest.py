import pytest
from database import get_connection

@pytest.fixture
def db_connection():
    conn = get_connection(
        database_name="sales_automation_test"
    )

    try:
        if conn.info.dbname == "sales_automation_test":
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM sales")
        else:
            raise RuntimeError(
                "Integration tests must use sales_automation_test"
                )
        yield conn

    finally:
        conn.close()