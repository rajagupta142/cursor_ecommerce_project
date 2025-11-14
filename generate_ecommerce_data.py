import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

ROOT = Path(__file__).parent

NUM_CUSTOMERS = 50
NUM_PRODUCTS = 100
NUM_ORDERS = 500
MIN_ITEMS_PER_ORDER = 2
MAX_ITEMS_PER_ORDER = 4
NUM_PAYMENTS = NUM_ORDERS  # one per order

first_names = [
    "Alex", "Jordan", "Taylor", "Morgan", "Casey", "Jamie", "Riley", "Cameron",
    "Drew", "Parker", "Quinn", "Reese", "Hayden", "Skyler", "Avery", "Logan",
    "Rowan", "Elliot", "Harper", "Finley"
]

last_names = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
    "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez",
    "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"
]

product_adjectives = [
    "Advanced", "Eco", "Premium", "Compact", "Portable", "Smart", "Classic",
    "Deluxe", "Ultra", "Pro", "Essential", "Hybrid", "Wireless", "Modern",
    "Vintage", "Dynamic"
]

product_items = [
    "Speaker", "Headphones", "Backpack", "Watch", "Camera", "Blender",
    "Notebook", "Sneakers", "Jacket", "Coffee Maker", "Desk Lamp", "Monitor",
    "Keyboard", "Mouse", "Router", "Fitness Tracker", "Vacuum", "Drone",
    "Tablet", "Smartphone", "Game Console", "E-reader", "Water Bottle",
    "Sunglasses", "Tent", "Sleeping Bag", "Cookware Set", "Cutlery Set",
    "Air Purifier", "Projector"
]

categories = [
    "Electronics", "Home & Kitchen", "Sports", "Outdoors", "Fashion",
    "Office", "Health", "Toys"
]

payment_methods = ["card", "cod", "upi", "netbanking"]


def random_datetime(start_days_ago: int, end_days_ago: int) -> datetime:
    now = datetime.utcnow()
    delta_days = random.randint(end_days_ago, start_days_ago)
    random_seconds = random.randint(0, 23 * 3600 + 3599)
    return now - timedelta(days=delta_days, seconds=random_seconds)


def format_iso(dt: datetime) -> str:
    return dt.replace(microsecond=0).isoformat()


def generate_customers():
    customers = []
    for customer_id in range(1, NUM_CUSTOMERS + 1):
        first = random.choice(first_names)
        last = random.choice(last_names)
        name = f"{first} {last}"
        email = f"{first.lower()}.{last.lower()}{random.randint(1, 999)}@example.com"
        phone = f"+1-555-{random.randint(100, 999):03d}-{random.randint(1000, 9999):04d}"
        created_at = format_iso(random_datetime(730, 1))
        customers.append(
            {
                "customer_id": customer_id,
                "name": name,
                "email": email,
                "phone": phone,
                "created_at": created_at,
            }
        )
    return customers


def generate_products():
    products = []
    seen_names = set()
    for product_id in range(1, NUM_PRODUCTS + 1):
        name = ""
        while not name or name in seen_names:
            name = f"{random.choice(product_adjectives)} {random.choice(product_items)}"
        seen_names.add(name)
        category = random.choice(categories)
        price = round(random.uniform(5.0, 500.0), 2)
        products.append(
            {
                "product_id": product_id,
                "name": name,
                "category": category,
                "price": price,
            }
        )
    return products


def generate_orders(customers):
    orders = []
    for order_id in range(1, NUM_ORDERS + 1):
        customer = random.choice(customers)
        order_date = random_datetime(365, 0)
        orders.append(
            {
                "order_id": order_id,
                "customer_id": customer["customer_id"],
                "order_date": order_date,
                "total_amount": 0.0,
            }
        )
    return orders


def generate_order_items(orders, products):
    order_items = []
    order_totals = {order["order_id"]: 0.0 for order in orders}
    order_item_id = 1
    for order in orders:
        num_items = random.randint(MIN_ITEMS_PER_ORDER, MAX_ITEMS_PER_ORDER)
        for _ in range(num_items):
            product = random.choice(products)
            quantity = random.randint(1, 5)
            price = product["price"]
            line_total = price * quantity
            order_totals[order["order_id"]] += line_total
            order_items.append(
                {
                    "order_item_id": order_item_id,
                    "order_id": order["order_id"],
                    "product_id": product["product_id"],
                    "quantity": quantity,
                    "price": price,
                }
            )
            order_item_id += 1
    for order in orders:
        order["total_amount"] = round(order_totals[order["order_id"]], 2)
    return order_items


def generate_payments(orders):
    payments = []
    payment_id = 1
    for order in orders:
        status = "success" if random.random() < 0.9 else "failed"
        method = random.choice(payment_methods)
        order_date = order["order_date"]
        paid_at_dt = order_date + timedelta(hours=random.randint(1, 72))
        if status == "failed":
            paid_at_dt = order_date + timedelta(hours=random.randint(0, 6))
        payments.append(
            {
                "payment_id": payment_id,
                "order_id": order["order_id"],
                "payment_method": method,
                "status": status,
                "paid_at": format_iso(paid_at_dt),
            }
        )
        payment_id += 1
    return payments


def write_csv(path, fieldnames, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def main():
    customers = generate_customers()
    products = generate_products()
    orders = generate_orders(customers)
    order_items = generate_order_items(orders, products)
    payments = generate_payments(orders[:NUM_PAYMENTS])

    write_csv(
        ROOT / "customers.csv",
        ["customer_id", "name", "email", "phone", "created_at"],
        customers,
    )
    write_csv(
        ROOT / "products.csv",
        ["product_id", "name", "category", "price"],
        products,
    )
    write_csv(
        ROOT / "orders.csv",
        ["order_id", "customer_id", "order_date", "total_amount"],
        [
            {
                "order_id": o["order_id"],
                "customer_id": o["customer_id"],
                "order_date": format_iso(o["order_date"]),
                "total_amount": f"{o['total_amount']:.2f}",
            }
            for o in orders
        ],
    )
    write_csv(
        ROOT / "order_items.csv",
        ["order_item_id", "order_id", "product_id", "quantity", "price"],
        [
            {
                **item,
                "price": f"{item['price']:.2f}",
            }
            for item in order_items
        ],
    )
    write_csv(
        ROOT / "payments.csv",
        ["payment_id", "order_id", "payment_method", "status", "paid_at"],
        payments,
    )


if __name__ == "__main__":
    main()

