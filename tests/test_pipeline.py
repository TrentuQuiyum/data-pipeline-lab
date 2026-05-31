from pathlib import Path

import duckdb

from src.pipeline import run_pipeline


def test_pipeline_builds_gold_tables(tmp_path: Path) -> None:
    db_path = tmp_path / "test_retail.duckdb"

    results = run_pipeline(db_path)

    assert all(item["passed"] for item in results)

    with duckdb.connect(str(db_path)) as connection:
        daily_rows = connection.execute("select count(*) from gold_daily_sales").fetchone()[0]
        customer_rows = connection.execute(
            "select count(*) from gold_customer_lifetime_value"
        ).fetchone()[0]
        revenue = connection.execute(
            "select sum(completed_revenue) from gold_daily_sales"
        ).fetchone()[0]

    assert daily_rows == 5
    assert customer_rows == 5
    assert float(revenue) == 899.25
