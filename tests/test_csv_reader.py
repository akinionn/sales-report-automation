from main import CSVReader
import pandas as pd
import pytest
def test_valid_csv(tmp_path):
    csv_file = tmp_path / "sales.csv"

    csv_file.write_text(
        "order_id,date,product,amount\n"
        "1,2026-01-05,Laptop,50000\n",
        encoding="utf-8"
    )

    csv_reader = CSVReader()

    readed = csv_reader.read(csv_file)

    assert type(readed) is pd.DataFrame and len(readed) and isinstance(readed.loc[0, "date"], pd.Timestamp)

def test_empty_csv(tmp_path):
    csv_file = tmp_path / "sales.csv"

    csv_file.write_text(
        "order_id,date,product,amount\n",
        encoding="utf-8"
    )

    csv_reader = CSVReader()

    with pytest.raises(ValueError):
        csv_reader.read(csv_file)

def test_without_amount_csv(tmp_path):
    csv_file = tmp_path / "sales.csv"

    csv_file.write_text(
        "order_id,date,product\n"
        "1,2026-01-05,Laptop\n",
        encoding="utf-8"
    )

    csv_reader = CSVReader()

    with pytest.raises(ValueError):
        csv_reader.read(csv_file)

def test_uncorrect_date_csv(tmp_path):
    csv_file = tmp_path / "sales.csv"

    csv_file.write_text(
        "order_id,date,product\n"
        "1,uncorect,Laptop\n",
        encoding="utf-8"
    )

    csv_reader = CSVReader()

    with pytest.raises(ValueError):
        csv_reader.read(csv_file)