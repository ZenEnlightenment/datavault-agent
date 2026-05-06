from __future__ import annotations

import csv
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "sales_orders.csv"
DB_PATH = ROOT / "data" / "demo_sales.sqlite"


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("DROP TABLE IF EXISTS mart_sales_orders")
        connection.execute(
            """
            CREATE TABLE mart_sales_orders (
                order_id TEXT PRIMARY KEY,
                paid_at TEXT NOT NULL,
                region_name TEXT NOT NULL,
                category_name TEXT NOT NULL,
                channel_name TEXT NOT NULL,
                gmv REAL NOT NULL
            )
            """
        )
        with CSV_PATH.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            connection.executemany(
                """
                INSERT INTO mart_sales_orders (
                    order_id, paid_at, region_name, category_name, channel_name, gmv
                )
                VALUES (
                    :order_id, :paid_at, :region_name, :category_name, :channel_name, :gmv
                )
                """,
                list(reader),
            )
        connection.commit()
    print(f"Initialized demo database: {DB_PATH}")


if __name__ == "__main__":
    main()
