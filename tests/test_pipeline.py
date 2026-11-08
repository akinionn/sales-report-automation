from main import CSVReader, clean_sales, build_monthly_report
import pandas as pd
import pytest

def test_pipeline(tmp_path):
    csv_file = tmp_path / "sales.csv"

    csv_file.write_text(
        "order_id,date,amount\n"
        "1,2026-01-05,50000\n"
        "2,2026-01-12,1500\n"
        "3,2026-01-20,4000\n"
        "3,2026-01-20,4000\n"
        "4,2026-02-03,20000\n",
        encoding="utf-8"
    )

    df = pd.read_csv(csv_file)

    df["date"] = pd.to_datetime(df["date"])

    df_cleaned = clean_sales(df)

    df_report = build_monthly_report(df_cleaned)
    
    assert len(df_cleaned) == 4
    assert df_report.loc[0, "revenue"] == 55500
    assert df_report.loc[1, "revenue"] == 20000
    assert list(df_report.columns) == ["month", "revenue"]

def test_unknown_sum_pipeline(tmp_path):
    csv_file = tmp_path / "sales.csv"

    csv_file.write_text(
        "order_id,date,amount\n"
        "1,2026-01-05,unknown\n"
        "2,2026-01-12,1500\n"
        "3,2026-01-20,4000\n"
        "3,2026-01-20,4000\n"
        "4,2026-02-03,20000\n",
        encoding="utf-8"
    )

    df = pd.read_csv(csv_file)

    df["date"] = pd.to_datetime(df["date"])

    with pytest.raises(ValueError,  match="Некорректные даты"):
        clean_sales(df)