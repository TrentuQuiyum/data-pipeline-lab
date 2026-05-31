from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT_DIR / "data" / "raw"
WAREHOUSE_DIR = ROOT_DIR / "data" / "warehouse"
REPORTS_DIR = ROOT_DIR / "reports"
DB_PATH = WAREHOUSE_DIR / "retail.duckdb"

ORDERS_CSV = RAW_DIR / "orders.csv"
CUSTOMERS_CSV = RAW_DIR / "customers.csv"
