from __future__ import annotations

from dataclasses import dataclass

import duckdb


@dataclass(frozen=True)
class QualityCheck:
    name: str
    sql: str
    expected: int = 0


CHECKS = [
    QualityCheck(
        "orders_have_unique_ids",
        """
        select count(*)
        from (
            select order_id
            from bronze_orders
            group by order_id
            having count(*) > 1
        )
        """,
    ),
    QualityCheck(
        "orders_reference_known_customers",
        """
        select count(*)
        from bronze_orders o
        left join bronze_customers c using (customer_id)
        where c.customer_id is null
        """,
    ),
    QualityCheck(
        "order_amounts_are_positive",
        """
        select count(*)
        from bronze_orders
        where quantity <= 0 or unit_price <= 0
        """,
    ),
    QualityCheck(
        "statuses_are_valid",
        """
        select count(*)
        from bronze_orders
        where status not in ('completed', 'returned', 'cancelled')
        """,
    ),
]


def run_quality_checks(connection: duckdb.DuckDBPyConnection) -> list[dict[str, object]]:
    results = []
    for check in CHECKS:
        actual = connection.execute(check.sql).fetchone()[0]
        results.append(
            {
                "name": check.name,
                "expected": check.expected,
                "actual": actual,
                "passed": actual == check.expected,
            }
        )
    return results


def assert_quality(results: list[dict[str, object]]) -> None:
    failed = [result for result in results if not result["passed"]]
    if failed:
        details = ", ".join(f"{item['name']}={item['actual']}" for item in failed)
        raise RuntimeError(f"Data quality checks failed: {details}")
