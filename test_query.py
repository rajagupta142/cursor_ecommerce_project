import sqlite3

# Connect to your SQLite database
conn = sqlite3.connect("ecommerce.db")
cursor = conn.cursor()

# List of all tables
tables = ["customers", "orders", "products", "order_items", "payments"]

print("==== Table Row Counts ====")
for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"{table}: {count} rows")

print("\n==== First 5 Rows of Each Table ====")
for table in tables:
    cursor.execute(f"SELECT * FROM {table} LIMIT 5")
    rows = cursor.fetchall()
    print(f"\nTable: {table}")
    for row in rows:
        print(row)

print("\n==== LEFT JOIN Query (Test) ====")
# LEFT JOIN ensures all orders are shown even if some related data is missing
query = """
SELECT 
    o.order_id,
    c.name AS customer_name,
    p.product_name,
    oi.quantity,
    o.order_date
FROM orders o
LEFT JOIN customers c ON o.customer_id = c.customer_id
LEFT JOIN order_items oi ON o.order_id = oi.order_id
LEFT JOIN products p ON oi.product_id = p.product_id
ORDER BY o.order_date
LIMIT 20;
"""

cursor.execute(query)
results = cursor.fetchall()

for row in results:
    print(row)

# Close connection
conn.close()
