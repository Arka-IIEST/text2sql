import os, random
from datetime import date, timedelta, datetime
import psycopg
from faker import Faker
from dotenv import load_dotenv

load_dotenv()
fake = Faker("en_IN")
random.seed(42)  # same data every run -> reproducible eval
TODAY = date.today()

def rand_date(days_back):
    return TODAY - timedelta(days=random.randint(0, days_back))

with psycopg.connect(os.environ["ADMIN_DB_URL"]) as conn, conn.cursor() as cur:
    cur.execute("TRUNCATE payments, orders, customers RESTART IDENTITY CASCADE")

    # 500 customers, each with a behaviour type
    customers = []
    for i in range(500):
        kind = random.choices(["normal", "big_spender", "frequent"], [0.85, 0.07, 0.08])[0]
        cur.execute(
            "INSERT INTO customers (name, email, city, signup_date) VALUES (%s,%s,%s,%s) RETURNING id",
            (fake.name(), f"user{i}@example.com", fake.city(), rand_date(540)),
        )
        customers.append((cur.fetchone()[0], kind))

    # orders: frequent buyers order often but small; big spenders rarely but large
    for cid, kind in customers:
        n_orders = {"normal": random.randint(1, 8), "big_spender": random.randint(2, 4),
                    "frequent": random.randint(20, 35)}[kind]
        for _ in range(n_orders):
            amount = {"normal": random.uniform(300, 4000), "big_spender": random.uniform(15000, 60000),
                      "frequent": random.uniform(200, 1200)}[kind]
            status = random.choices(["delivered", "cancelled", "returned"], [0.85, 0.1, 0.05])[0]
            odate = rand_date(365)
            cur.execute(
                "INSERT INTO orders (customer_id, order_date, status, total_amount) VALUES (%s,%s,%s,%s) RETURNING id",
                (cid, odate, status, round(amount, 2)),
            )
            oid = cur.fetchone()[0]
            if status != "cancelled":   # cancelled orders have no payment
                paid_at = datetime.combine(odate, datetime.min.time()) + timedelta(hours=random.randint(0, 48))
                cur.execute(
                    "INSERT INTO payments (order_id, amount, method, paid_at) VALUES (%s,%s,%s,%s)",
                    (oid, round(amount, 2), random.choice(["upi", "card", "netbanking", "cod"]), paid_at),
                )
    conn.commit()
print("Seeded.")