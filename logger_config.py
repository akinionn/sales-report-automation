from pathlib import Path
import logging

def setup_logging():
    
    Path("logs").mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("ETL")
    logger.setLevel(logging.INFO)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    log_path = Path("logs") / "etl.log"

    file_handler = logging.FileHandler(
        log_path,
        mode="a",
        encoding="utf-8"
    )

    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger