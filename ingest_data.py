from __future__ import annotations
import sqlite3
from pathlib import Path

import pandas as pd


DB_NAME = "ecommerce.db"

TABLE_DEFINITIONS = {
    "customers": """
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
    """,
    "products": """
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL
        );
    """,
    "orders": """
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            total_amount REAL NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        );
    """,
    "order_items": """
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );
    """,
    "payments": """
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            payment_method TEXT NOT NULL,
            status TEXT NOT NULL,
            paid_at TEXT NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        );
    """,
}

CSV_FILES = {
    "customers": "customers.csv",
    "products": "products.csv",
    "orders": "orders.csv",
    "order_items": "order_items.csv",
    "payments": "payments.csv",
}


def initialize_database(conn: sqlite3.Connection) -> None:
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    for table in reversed(list(TABLE_DEFINITIONS.keys())):
        cursor.execute(f"DROP TABLE IF EXISTS {table};")
    for statement in TABLE_DEFINITIONS.values():
        cursor.execute(statement)
    conn.commit()


def load_csv_data(base_path: Path) -> dict[str, pd.DataFrame]:
    dataframes = {}
    for table, filename in CSV_FILES.items():
        csv_path = base_path / filename
        dataframes[table] = pd.read_csv(csv_path)
    return dataframes


def insert_data(conn: sqlite3.Connection, dataframes: dict[str, pd.DataFrame]) -> None:
    for table, df in dataframes.items():
        df.to_sql(table, conn, if_exists="append", index=False)


def main() -> None:
    base_path = Path(__file__).parent
    db_path = base_path / DB_NAME

    conn = sqlite3.connect(db_path)
    try:
        initialize_database(conn)
        dataframes = load_csv_data(base_path)
        insert_data(conn, dataframes)
        print("Data Ingested Successfully")
    finally:
        conn.close()


if __name__ == "__main__":
    main()


# Connect to the database
conn = sqlite3.connect("ecommerce.db")

# List of CSV files and their table names
files = {
    "customers.csv": "customers",
    "orders.csv": "orders",
    "products.csv": "products",
    "order_items.csv": "order_items",
    "payments.csv": "payments"
}

# Ingest CSV files into SQLite
for csv_file, table_name in files.items():
    df = pd.read_csv(csv_file)
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    print(f"Ingested {csv_file} into {table_name} table.")

conn.close()
