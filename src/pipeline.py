from __future__ import annotations

import argparse
from pathlib import Path

import duckdb

from src.config import CUSTOMERS_CSV, DB_PATH, ORDERS_CSV, REPORTS_DIR, WAREHOUSE_DIR
from src.quality import assert_quality, run_quality_checks
from src.report import write_report


def connect(db_path: Path = DB_PATH) -> duckdb.DuckDBPyConnection:
    WAREHOUSE_DIR.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(db_path))


def load_bronze(connection: duckdb.DuckDBPyConnection) -> None:
    connection.execute(
        """
        create or replace table bronze_customers as
        select *
        from read_csv_auto(?, header = true)
        """,
        [str(CUSTOMERS_CSV)],
    )
    connection.execute(
        """
        create or replace table bronze_orders as
        select *
        from read_csv_auto(?, header = true)
        """,
        [str(ORDERS_CSV)],
    )


def build_silver(connection: duckdb.DuckDBPyConnection) -> None:
    connection.execute(
        """
        create or replace table silver_orders as
        select
            o.order_id,
            o.customer_id,
            c.customer_name,
            c.segment,
            c.country,
            cast(o.order_ts as timestamp) as order_ts,
            cast(o.order_ts as date) as order_date,
            lower(o.product_category) as product_category,
            cast(o.quantity as integer) as quantity,
            cast(o.unit_price as decimal(12, 2)) as unit_price,
            cast(o.quantity * o.unit_price as decimal(12, 2)) as gross_amount,
            o.status
        from bronze_orders o
        inner join bronze_customers c using (customer_id)
        """
    )


def build_gold(connection: duckdb.DuckDBPyConnection) -> None:
    connection.execute(
        """
        create or replace table gold_daily_sales as
        select
            order_date,
            count(*) as order_count,
            sum(case when status = 'completed' then gross_amount else 0 end) as completed_revenue,
            sum(case when status = 'returned' then gross_amount else 0 end) as returned_revenue,
            sum(case when status = 'cancelled' then gross_amount else 0 end) as cancelled_revenue
        from silver_orders
        group by order_date
        order by order_date
        """
    )
    connection.execute(
        """
        create or replace table gold_customer_lifetime_value as
        select
            customer_id,
            customer_name,
            segment,
            country,
            count(*) as total_orders,
            sum(case when status = 'completed' then gross_amount else 0 end) as lifetime_value
        from silver_orders
        group by customer_id, customer_name, segment, country
        order by lifetime_value desc
        """
    )


def export_gold_tables(connection: duckdb.DuckDBPyConnection) -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    daily_sales_path = str(REPORTS_DIR / "gold_daily_sales.csv").replace("'", "''")
    lifetime_value_path = str(REPORTS_DIR / "gold_customer_lifetime_value.csv").replace(
        "'", "''"
    )
    connection.execute(
        f"copy gold_daily_sales to '{daily_sales_path}' (header, delimiter ',')"
    )
    connection.execute(
        f"copy gold_customer_lifetime_value to '{lifetime_value_path}' (header, delimiter ',')"
    )


def run_pipeline(db_path: Path = DB_PATH) -> list[dict[str, object]]:
    with connect(db_path) as connection:
        load_bronze(connection)
        quality_results = run_quality_checks(connection)
        assert_quality(quality_results)
        build_silver(connection)
        build_gold(connection)
        export_gold_tables(connection)
        write_report(connection, quality_results)
        return quality_results


def check_pipeline(db_path: Path = DB_PATH) -> list[dict[str, object]]:
    with connect(db_path) as connection:
        quality_results = run_quality_checks(connection)
        assert_quality(quality_results)
        return quality_results


def reset_pipeline(db_path: Path = DB_PATH) -> None:
    if db_path.exists():
        db_path.unlink()
    for report in REPORTS_DIR.glob("*.csv"):
        report.unlink()
    for report in REPORTS_DIR.glob("*.md"):
        report.unlink()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local DuckDB data pipeline.")
    parser.add_argument("command", choices=["run", "check", "reset"], nargs="?", default="run")
    args = parser.parse_args()

    if args.command == "run":
        results = run_pipeline()
        print(f"Pipeline complete. {sum(item['passed'] for item in results)} checks passed.")
    elif args.command == "check":
        results = check_pipeline()
        print(f"Data quality OK. {sum(item['passed'] for item in results)} checks passed.")
    else:
        reset_pipeline()
        print("Pipeline outputs removed.")


if __name__ == "__main__":
    main()
