"""Token counting, cost calculation, SQLite log and daily budget."""
import json
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

import tiktoken

HERE = Path(__file__).parent
CONFIG = json.loads((HERE / "config.json").read_text())
DB_PATH = HERE / "usage.db"


class ContextLimitExceeded(Exception):
    pass


class BudgetExceeded(Exception):
    pass


def count_tokens(messages: list[dict], model: str) -> int:
    """Estimate input tokens; refuse a request that cannot fit the context window."""
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:  # e.g. Gemini: tiktoken has no tokenizer for it, so approximate
        encoding = tiktoken.get_encoding("o200k_base")
    # About 3 tokens of overhead per message, plus 3 to prime the reply
    total = 3 + sum(
        3 + len(encoding.encode(m["role"], disallowed_special=()))
        + len(encoding.encode(m["content"], disallowed_special=()))
        for m in messages
    )
    limit = CONFIG["models"][model]["context_limit"]
    needed = total + CONFIG["max_output_tokens"]  # leave room for the reply
    if needed > limit:
        raise ContextLimitExceeded(f"Request needs {needed} tokens; the limit is {limit}.")
    return total


def count_text(text: str) -> int:
    return len(tiktoken.get_encoding("o200k_base").encode(text, disallowed_special=()))


def compute_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    price = CONFIG["models"][model]
    return (input_tokens * price["input_per_million"]
            + output_tokens * price["output_per_million"]) / 1_000_000


def _connect():
    db = sqlite3.connect(DB_PATH, timeout=10, isolation_level=None)
    db.execute("""CREATE TABLE IF NOT EXISTS calls (
        id INTEGER PRIMARY KEY, timestamp TEXT, model TEXT, estimated_input INTEGER,
        input_tokens INTEGER, output_tokens INTEGER, cost_usd REAL, status TEXT)""")
    return db


def _today_totals(db):
    today = datetime.now().date().isoformat()
    return db.execute(
        """SELECT COUNT(*), COALESCE(SUM(input_tokens), 0),
                  COALESCE(SUM(output_tokens), 0), COALESCE(SUM(cost_usd), 0)
           FROM calls WHERE substr(timestamp, 1, 10) = ?""", (today,)).fetchone()


def reserve(model: str, estimated_input: int) -> int:
    """Check the budget and hold the worst-case cost, so parallel calls cannot overshoot."""
    worst = compute_cost(model, estimated_input, CONFIG["max_output_tokens"])
    with closing(_connect()) as db:
        db.execute("BEGIN IMMEDIATE")  # one writer at a time
        spent = _today_totals(db)[3]
        if spent + worst > CONFIG["daily_budget_usd"]:
            db.execute("ROLLBACK")
            raise BudgetExceeded(
                f"Daily budget of ${CONFIG['daily_budget_usd']} reached "
                f"(spent ${spent:.6f}, this call could cost ${worst:.6f}).")
        cursor = db.execute(
            "INSERT INTO calls VALUES (NULL, ?, ?, ?, ?, ?, ?, 'pending')",
            (datetime.now().astimezone().isoformat(timespec="seconds"), model,
             estimated_input, estimated_input, CONFIG["max_output_tokens"], worst))
        db.execute("COMMIT")
        return cursor.lastrowid


def record(call_id: int, model: str, input_tokens: int, output_tokens: int, status: str) -> float:
    cost = compute_cost(model, input_tokens, output_tokens)
    with closing(_connect()) as db:
        db.execute("""UPDATE calls SET input_tokens = ?, output_tokens = ?,
                      cost_usd = ?, status = ? WHERE id = ?""",
                   (input_tokens, output_tokens, cost, status, call_id))
    return cost


def today_usage() -> dict:
    with closing(_connect()) as db:
        calls, input_tokens, output_tokens, cost = _today_totals(db)
    budget = CONFIG["daily_budget_usd"]
    return {
        "date": datetime.now().date().isoformat(),
        "calls": calls,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "total_cost_usd": round(cost, 6),
        "daily_budget_usd": budget,
        "remaining_usd": round(max(budget - cost, 0), 6),
    }
