from __future__ import annotations

import duckdb

from src.config import REPORTS_DIR


def _scalar(connection: duckdb.DuckDBPyConnection, sql: str) -> object:
    return connection.execute(sql).fetchone()[0]


def write_report(
    connection: duckdb.DuckDBPyConnection, quality_results: list[dict[str, object]]
) -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    total_orders = _scalar(connection, "select count(*) from silver_orders")
    total_revenue = _scalar(
        connection,
        "select coalesce(sum(gross_amount), 0) from silver_orders where status = 'completed'",
    )
    top_segment = _scalar(
        connection,
        """
        select segment
        from gold_customer_lifetime_value
        group by segment
        order by sum(lifetime_value) desc
        limit 1
        """,
    )

    check_lines = [
        f"- {item['name']}: {'PASS' if item['passed'] else 'FAIL'}"
        for item in quality_results
    ]

    report = f"""# Retail Pipeline Summary

## Metrics
- Total orders: {total_orders}
- Completed revenue: ${total_revenue}
- Highest-value segment: {top_segment}

## Data quality
{chr(10).join(check_lines)}

## Outputs
- `reports/gold_daily_sales.csv`
- `reports/gold_customer_lifetime_value.csv`
- `data/warehouse/retail.duckdb`
"""

    (REPORTS_DIR / "summary.md").write_text(report, encoding="utf-8")
