import sqlite3
import random
from datetime import datetime, timedelta


def create_database(db_path: str = "business.db", seed: int = 42) -> None:
    random.seed(seed)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS orders;")
    cursor.execute("DROP TABLE IF EXISTS customers;")

    cursor.execute("""
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            segment TEXT NOT NULL,
            country TEXT NOT NULL,
            signup_date TEXT NOT NULL
        );
    """)

    cursor.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            discount REAL NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
        );
    """)

    segments = ["Enterprise", "SMB", "Startup"]
    countries = ["USA", "UK", "Germany", "Canada", "UAE"]
    categories = ["Cloud API", "Data Analytics", "AI Evaluation", "Consulting"]

    customers = []
    base_signup = datetime(2025, 1, 1)
    for cid in range(1, 51):
        signup = base_signup + timedelta(days=random.randint(0, 180))
        customers.append((
            cid,
            f"Client_{cid:02d}",
            random.choice(segments),
            random.choice(countries),
            signup.strftime("%Y-%m-%d")
        ))

    cursor.executemany(
        "INSERT INTO customers VALUES (?, ?, ?, ?, ?);",
        customers
    )

    orders = []
    base_order = datetime(2025, 6, 1)
    for oid in range(1, 301):
        cid = random.randint(1, 50)
        odate = base_order + timedelta(days=random.randint(0, 360))
        cat = random.choice(categories)
        base_price = {
            "Cloud API": random.uniform(120, 600),
            "Data Analytics": random.uniform(250, 950),
            "AI Evaluation": random.uniform(300, 1200),
            "Consulting": random.uniform(400, 1500),
        }[cat]
        discount = random.choice([0.0, 0.05, 0.10, 0.15])
        orders.append((
            oid,
            cid,
            odate.strftime("%Y-%m-%d"),
            cat,
            round(base_price, 2),
            discount
        ))

    cursor.executemany(
        "INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?);",
        orders
    )

    conn.commit()
    conn.close()
    print(f"Database '{db_path}' created successfully with 50 customers and 300 orders.")


if __name__ == "__main__":
    create_database()
