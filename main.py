from pathlib import Path
from logger_config import setup_logging
from database import get_connection, SalesRepository
import pandas as pd

class FileManager:
    def __init__(self, folder: str):
        self._folder = Path(folder)

    def get_csv_files(self) -> list[Path]:

        if not self._folder.exists():
            raise FileNotFoundError("Директория не существует")

        if not self._folder.is_dir():
            raise NotADirectoryError("Путь не является директорией")

        all_csv = []
        for file in self._folder.glob("*.csv"):
            all_csv.append(file)
        return all_csv

    def count_files(self) -> int:
        return len(self.get_csv_files())

class CSVReader:
    def read(self, filepath: Path) -> pd.DataFrame:
        required_columns = {"order_id", "date", "product", "amount"}
        try:
            df = pd.read_csv(filepath)
            if df.empty:
                raise ValueError(f"Нет записей в файле {filepath}")
        except pd.errors.EmptyDataError as e:
            raise ValueError(f"CSV-файл пустой: {filepath}") from e

        missing_columns = required_columns - set(df.columns)

        if missing_columns:
            raise ValueError(f"Отсутствуют столбцы: {missing_columns}")

        try:
            df["date"] = pd.to_datetime(df["date"])
        except (ValueError, TypeError) as e:
            raise ValueError(
                f"Некорректные даты в файле {filepath}"
            ) from e

        return df
    
def clean_sales(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    try:
        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="raise"
        )
    except ValueError as e:
        raise ValueError("Столбец amount не число") from e

    df = df.drop_duplicates(subset=["order_id"])
    df = df.sort_values(by="date")

    return df

def build_monthly_report(
    df: pd.DataFrame
) -> pd.DataFrame:
    df_report = df.groupby(df['date'].dt.to_period('M'))['amount'].sum()
    
    df_report = df_report.reset_index()
    df_report = df_report.rename(columns={
            "date": "month",
            "amount": "revenue"
    })

    return df_report
        


def main():
    logger = setup_logging()
    logger.info("ETL started")

    try:
        file_manager = FileManager("data")
        csv_reader = CSVReader()

        csv_files = file_manager.get_csv_files()

        logger.info("CSV files found: %d", len(csv_files))

        if not csv_files:
            logger.warning("No CSV files found")
            return

        data_frames = []

        for file in csv_files:
            logger.info("Reading file: %s", file.name)

            df = csv_reader.read(file)
            data_frames.append(df)

        df = pd.concat(data_frames, ignore_index=True)

        df_cleaned = clean_sales(df)

        logger.info(
            "Rows after cleaning: %d",
            len(df_cleaned)
        )

        df_report = build_monthly_report(df_cleaned)

        conn = get_connection()

        try:
            sr = SalesRepository(conn)

            sr.insert_sales(df_cleaned)

            logger.info(
                "Rows in PostgreSQL: %d",
                sr.count_sales()
            )

        finally:
            conn.close()

        output_dir = Path("output")
        output_dir.mkdir(parents=True, exist_ok=True)

        report_path = output_dir / "monthly_report.csv"

        df_report.to_csv(report_path, index=False)

        logger.info("Report saved: %s", report_path)

        logger.info("ETL completed successfully")

    except Exception:
        logger.exception("ETL pipeline failed")
        raise

if __name__ == "__main__":
    main()