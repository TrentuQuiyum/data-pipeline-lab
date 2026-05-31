# Data Pipeline Lab

A small, runnable data-engineering project based on the batch-pipeline ideas in the prompt. It loads raw CSV files, validates them, models them into a DuckDB warehouse, exports analytics tables, and writes a short run report.

## Stack

- Python orchestration
- DuckDB warehouse
- CSV source data
- Data quality checks in Python
- Pytest tests
- Docker Compose for repeatable local runs

## Project Flow

```text
data/raw/*.csv
  -> bronze DuckDB tables
  -> quality checks
  -> silver cleaned order model
  -> gold analytics tables
  -> reports/*.csv and reports/summary.md
```

## Run Locally

```bash
cd data-pipeline-lab
python -m pip install -r requirements.txt
make run
```

Useful commands:

```bash
make check
make test
make reset
```

## Run With Docker

```bash
cd data-pipeline-lab
make docker-up
```

The generated warehouse is written to `data/warehouse/retail.duckdb`, and the exported analytics files are written to `reports/`.

## Tables

Bronze:

- `bronze_orders`
- `bronze_customers`

Silver:

- `silver_orders`

Gold:

- `gold_daily_sales`
- `gold_customer_lifetime_value`

## Data Quality Checks

- Order IDs are unique
- Orders reference known customers
- Quantities and unit prices are positive
- Status values are valid

## Next Extensions

- Add Airflow as the scheduler
- Add MinIO to simulate S3 storage
- Add dbt models for the silver and gold layers
- Add a small dashboard with Metabase or Streamlit
