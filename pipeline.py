import os
import re

import psycopg
from dotenv import load_dotenv

from llm import ask_json
from models import Analysis, SQLResult, FinalAnswer
from schema_context import get_schema_text

load_dotenv()

SCHEMA = get_schema_text()

# ---------------------------------------------------------------- Stage 1: ambiguity detection
ANALYZE_PROMPT = f"""You are the clarification engine of a text-to-SQL system.
Database schema:
{SCHEMA}

First decide whether the message is a question about this database at all.
If the message is not a question about this database (greeting, goodbye, chit-chat, unrelated topic),
set is_data_question=false and is_ambiguous=false.

Otherwise set is_data_question=true and decide whether the question is ambiguous.
A question IS ambiguous only if: it uses a vague term (e.g. "best", "top", "active", "loyal", "performance")
whose reasonable interpretations would produce DIFFERENT SQL results, and neither the schema nor the
business rules above settle it.
A question is NOT ambiguous just because it mentions time periods covered by the business rules.
If earlier clarifications are given, take them into account; if they resolve the ambiguity, return is_ambiguous=false.
If ambiguous, write one short clarifying_question and 2-4 concrete options."""


def analyze(question: str, clarifications: list[str] | None = None) -> Analysis:
    user = f"Question: {question}"
    if clarifications:
        user += "\nClarifications from user:\n" + "\n".join(clarifications)
    return ask_json(ANALYZE_PROMPT, user, Analysis)


# ---------------------------------------------------------------- Stage 2: SQL generation
SQL_PROMPT = f"""You write PostgreSQL queries.
Database schema:
{SCHEMA}

Rules:
- Return exactly ONE SELECT query (CTEs allowed). Never modify data.
- Use CURRENT_DATE for relative dates.
- Select only the columns needed to answer the question.
- Give every selected column a unique name (use aliases like customer_id, order_id).
- Respect the user's clarifications exactly. List any assumptions you made."""


def generate_sql(question: str, clarifications: list[str] | None = None,
                 error: str | None = None, previous_sql: str | None = None) -> SQLResult:
    user = f"Question: {question}"
    if clarifications:
        user += "\nClarifications from user:\n" + "\n".join(clarifications)
    if error:
        user += f"\n\nYour previous query:\n{previous_sql}\nfailed with error:\n{error}\nFix it."
    return ask_json(SQL_PROMPT, user, SQLResult)


# ---------------------------------------------------------------- Safety layer #2: check SQL before running
FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|create|truncate|grant|revoke|copy)\b", re.I
)


def check_sql(sql: str) -> str:
    sql = sql.strip().rstrip(";").strip()
    if ";" in sql:
        raise ValueError("Multiple statements are not allowed")
    if not re.match(r"^\s*(select|with)\b", sql, re.I):
        raise ValueError("Only SELECT queries are allowed")
    if FORBIDDEN.search(sql):
        raise ValueError("Forbidden keyword in query")
    return f"SELECT * FROM ({sql}) AS q LIMIT 200"   # cap result size


def run_sql(sql: str):
    with psycopg.connect(os.environ["APP_DB_URL"]) as conn:
        cur = conn.execute(sql)
        cols = [d.name for d in cur.description]
        return cols, cur.fetchall()


# ---------------------------------------------------------------- Stage 3: generate + execute with self-repair
def get_results(question: str, clarifications: list[str] | None = None, max_fixes: int = 2):
    result = generate_sql(question, clarifications)
    for attempt in range(max_fixes + 1):
        try:
            safe_sql = check_sql(result.sql)
            cols, rows = run_sql(safe_sql)
            return result, cols, rows
        except Exception as e:   # bad SQL or DB error -> let the LLM fix it
            if attempt == max_fixes:
                raise
            result = generate_sql(question, clarifications, error=str(e), previous_sql=result.sql)


# ---------------------------------------------------------------- Stage 4: rows -> human answer
def summarize(question: str, cols, rows) -> str:
    preview = [dict(zip(cols, r)) for r in rows[:20]]
    out = ask_json(
        "You explain SQL results to a business user in 1-3 sentences. Use only the data given.",
        f"Question: {question}\nResult rows ({len(rows)} total, first 20 shown): {preview}",
        FinalAnswer,
    )
    return out.answer