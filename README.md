# Sales Report Automation

## Overview
Sales Report Automation is an automated ETL pipeline
designed to process sales data from CSV files, validate
and clean records, store data in PostgreSQL, and generate
monthly revenue reports.

The project reduces manual data processing and automates
routine sales reporting.

## Features
- Automatic CSV file discovery and reading
- Input data validation
- Duplicate removal and data normalization
- PostgreSQL storage with UPSERT operations
- Idempotent data loading
- Monthly revenue report generation
- File and console logging
- Error handling
- Automated unit and integration tests
- Docker-based deployment

## Tech Stack

- Python 3.13
- Pandas
- PostgreSQL 17
- Psycopg 3
- pytest
- Docker
- Docker Compose
- python-dotenv
- Python Logging

## Architecture
```mermaid
flowchart TD
    A[CSV Files] --> B[File Manager]
    B --> C[CSV Reader]
    C --> D[Data Validation]
    D --> E[Data Cleaning]
    E --> F[(PostgreSQL UPSERT)]
    E --> G[Monthly Report]
    G --> H[CSV Output]

    E -.-> I[Logging]
    F -.-> I
    G -.-> I
```

## Project Structure
sales-report-automation/
├── data/
├── output/
├── logs/
├── tests/
├── main.py
├── database.py
├── logger_config.py
├── init.sql
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── requirements-dev.txt
├── .env.example
├── .gitignore
├── .dockerignore
└── README.md


## Installation and Configuration

Clone the repository:

    git clone https://github.com/akinionn/sales-report-automation.git
    cd sales-report-automation

Create a `.env` file based on `.env.example`.

Configure the PostgreSQL connection and set your
database password.

Place input CSV files in the `data/` directory.

## Running with Docker

Build and start the application:

    docker compose up --build

Run the ETL pipeline again:

    docker compose run --rm etl

View application logs:

    docker compose logs etl

Stop the application:

    docker compose down


## Running Locally

Requirements:

- Python 3.13
- PostgreSQL

Create a virtual environment:

    python -m venv .venv

Activate the virtual environment on Windows:

    .venv\Scripts\activate

Install dependencies:

    pip install -r requirements.txt

Create the PostgreSQL database, execute init.sql,
and configure the .env file.

Run the pipeline:

    python main.py

## Testing

Install development dependencies:

    pip install -r requirements-dev.txt

Create a separate PostgreSQL database named
sales_automation_test and initialize it using init.sql.

Run the test suite:

    python -m pytest -v

The test suite covers:

- CSV validation
- File management
- Data cleaning
- ETL pipeline execution
- PostgreSQL integration
- UPSERT idempotency
- Transaction atomicity
- Logging and error handling

## Example Output
month,revenue
2026-01,15500
2026-02,21500

## Limitations
- CSV is the only supported input format.
- Input files must follow a predefined schema.
- PostgreSQL is the only supported database.
- Large datasets may require additional memory.
- Reports are generated monthly in CSV format.
- No workflow orchestration.
- No automatic retry mechanism.
- No scheduled pipeline execution.
- Database updates and report generation are not atomic.