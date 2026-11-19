import logging
import pytest

import main


class FakeConnection:
    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


class FakeSalesRepository:
    def __init__(self, connection):
        self.connection = connection
        self.rows = 0

    def insert_sales(self, df):
        self.rows = len(df)

    def count_sales(self):
        return self.rows


@pytest.fixture
def isolated_environment(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    (tmp_path / "data").mkdir()
    (tmp_path / "output").mkdir()

    connection = FakeConnection()

    monkeypatch.setattr(
        main,
        "get_connection",
        lambda: connection
    )

    monkeypatch.setattr(
        main,
        "SalesRepository",
        FakeSalesRepository
    )

    return tmp_path, connection


def test_logging_success(isolated_environment, caplog):
    tmp_path, connection = isolated_environment

    csv_file = tmp_path / "data" / "sales.csv"

    csv_file.write_text(
        "order_id,date,product,amount\n"
        "1,2026-01-05,Laptop,50000\n"
        "2,2026-01-06,Mouse,1500\n",
        encoding="utf-8"
    )

    with caplog.at_level(logging.INFO, logger="ETL"):
        main.main()

    assert "ETL completed successfully" in caplog.text
    assert "Rows after cleaning: 2" in caplog.text
    assert "Rows in PostgreSQL: 2" in caplog.text

    assert connection.closed is True
    assert (tmp_path / "output" / "monthly_report.csv").exists()


def test_logging_invalid_amount(isolated_environment, caplog):
    tmp_path, connection = isolated_environment

    csv_file = tmp_path / "data" / "sales.csv"

    csv_file.write_text(
        "order_id,date,product,amount\n"
        "1,2026-01-05,Laptop,unknown\n",
        encoding="utf-8"
    )

    with caplog.at_level(logging.ERROR, logger="ETL"):
        with pytest.raises(ValueError, match="Столбец amount не число"):
            main.main()

    assert "ETL pipeline failed" in caplog.text
    assert "ETL completed successfully" not in caplog.text

    # Соединение не создавалось: ошибка обнаружена до БД
    assert connection.closed is False


def test_logging_no_files(isolated_environment, caplog, monkeypatch):
    tmp_path, connection = isolated_environment

    def forbidden_connection():
        raise AssertionError(
            "PostgreSQL не должен вызываться без CSV"
        )

    monkeypatch.setattr(
        main,
        "get_connection",
        forbidden_connection
    )

    with caplog.at_level(logging.WARNING, logger="ETL"):
        main.main()

    assert "No CSV files found" in caplog.text
    assert "ETL completed successfully" not in caplog.text
    assert connection.closed is False
