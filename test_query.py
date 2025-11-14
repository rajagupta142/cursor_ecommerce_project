import sqlite3

conn = sqlite3.connect("ecommerce.db")
cursor = conn.cursor()

tables = ["customers", "orders", "products", "order_items", "payments"]

for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"{table} rows: {count}")

conn.close()
