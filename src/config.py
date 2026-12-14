import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _get(name):
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing {name} in .env")
    return value


SOURCE = {
    "host": _get("SOURCE_DB_HOST"),
    "port": int(_get("SOURCE_DB_PORT")),
    "database": _get("SOURCE_DB_NAME"),
    "user": _get("SOURCE_DB_USER"),
    "password": _get("SOURCE_DB_PASSWORD"),
}

WAREHOUSE = {
    "host": _get("WAREHOUSE_DB_HOST"),
    "port": int(_get("WAREHOUSE_DB_PORT")),
    "database": _get("WAREHOUSE_DB_NAME"),
    "user": _get("WAREHOUSE_DB_USER"),
    "password": _get("WAREHOUSE_DB_PASSWORD"),
}

SOURCE_SCHEMA = "shop"
STAGING_SCHEMA = "staging"
LOG_DIR = BASE_DIR / "logs"

TABLES = [
    "categories",
    "customers",
    "addresses",
    "products",
    "orders",
    "order_items",
    "payments",
]