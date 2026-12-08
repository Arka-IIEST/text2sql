import os, psycopg
from dotenv import load_dotenv
load_dotenv()

# Your business knowledge. This is where you improve accuracy later.
DESCRIPTIONS = {
    "customers.signup_date": "date the customer created their account",
    "orders.status": "one of 'delivered','cancelled','returned'. Revenue = delivered orders only.",
    "orders.total_amount": "order value in INR",
    "payments.method": "one of 'upi','card','netbanking','cod'",
    "payments.paid_at": "timestamp when payment succeeded; cancelled orders have no payment row",
}

GLOSSARY = """
Business rules / defaults:
- "last month" = the previous full calendar month, i.e. order_date >= date_trunc('month', CURRENT_DATE) - INTERVAL '1 month'
  AND order_date < date_trunc('month', CURRENT_DATE)
- "this month" = from date_trunc('month', CURRENT_DATE) until today
- "revenue" / "sales" = SUM(total_amount) of orders with status = 'delivered'
- "new customers" = customers by signup_date
"""

def get_schema_text() -> str:
    with psycopg.connect(os.environ["APP_DB_URL"]) as conn:
        rows = conn.execute("""
            SELECT table_name, column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = 'public'
            ORDER BY table_name, ordinal_position
        """).fetchall()
    lines, current = [], None
    for table, col, dtype in rows:
        if table != current:
            lines.append(f"\nTable {table}:")
            current = table
        desc = DESCRIPTIONS.get(f"{table}.{col}", "")
        lines.append(f"  - {col} ({dtype}){' -- ' + desc if desc else ''}")
    lines.append("\nRelationships: orders.customer_id -> customers.id, payments.order_id -> orders.id")
    return "\n".join(lines) + "\n" + GLOSSARY

if __name__ == "__main__":
    print(get_schema_text())