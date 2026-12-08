import json, os, psycopg
from dotenv import load_dotenv
load_dotenv()

items = json.load(open("eval_set.json"))
with psycopg.connect(os.environ["APP_DB_URL"]) as conn:
    for it in items:
        try:
            rows = conn.execute(f"SELECT * FROM ({it['gold_sql']}) AS q LIMIT 200").fetchall()
            print(f"#{it['id']:<2} rows={len(rows):<4} {str(rows[:2])[:70]}")
        except Exception as e:
            print(f"#{it['id']:<2} ERROR {e}")