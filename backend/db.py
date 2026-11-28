import os

import psycopg
from psycopg.types.json import Jsonb

DSN = os.getenv("DATABASE_URL", "postgresql://solver:solver@localhost:5433/solver")
_ready = False


def _init():
    global _ready
    if _ready:
        return
    with psycopg.connect(DSN) as c:
        c.execute(
            "CREATE TABLE IF NOT EXISTS history ("
            "id SERIAL PRIMARY KEY, created_at TIMESTAMPTZ DEFAULT now(), "
            "problem TEXT, domain TEXT, summary TEXT, result JSONB)"
        )
    _ready = True


def save_history(problem, result):
    try:
        _init()
        a = result.get("analysis") or {}
        with psycopg.connect(DSN) as c:
            row = c.execute(
                "INSERT INTO history (problem, domain, summary, result) VALUES (%s, %s, %s, %s) RETURNING id",
                (problem, a.get("domain"), a.get("summary"), Jsonb(result)),
            ).fetchone()
        return row[0]
    except Exception as e:
        print(f"[DB] save failed: {e}", flush=True)
        return None


def list_history(limit=30):
    _init()
    with psycopg.connect(DSN) as c:
        rows = c.execute(
            "SELECT id, created_at, problem, domain, summary FROM history ORDER BY id DESC LIMIT %s",
            (limit,),
        ).fetchall()
    return [
        {"id": r[0], "created_at": r[1].isoformat(), "problem": r[2][:120], "domain": r[3], "summary": r[4]}
        for r in rows
    ]


def get_history(hid):
    _init()
    with psycopg.connect(DSN) as c:
        row = c.execute("SELECT problem, result FROM history WHERE id = %s", (hid,)).fetchone()
    if not row:
        return None
    return {"problem": row[0], "result": row[1]}
