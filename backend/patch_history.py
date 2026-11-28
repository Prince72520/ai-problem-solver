# ---------- db.py ----------
DB = '''import os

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
'''
open("db.py", "w", encoding="utf-8").write(DB)
print("db.py written")

# ---------- main.py ----------
m = open("main.py", encoding="utf-8").read()
if "save_history" in m:
    print("main.py ALREADY DONE")
else:
    m = m.replace(
        "from tools import probe",
        "from tools import probe\nfrom db import save_history, list_history, get_history",
        1,
    )
    m = m.replace(
        "return run_pipeline(problem.text, problem.image)",
        "result = run_pipeline(problem.text, problem.image)\n        result[\"id\"] = save_history(problem.text, result)\n        return result",
        1,
    )
    m += '''

@app.get("/history")
def history():
    try:
        return list_history()
    except Exception as e:
        print(f"[DB] list failed: {e}", flush=True)
        raise HTTPException(status_code=500, detail=f"History unavailable: {e}")


@app.get("/history/{hid}")
def history_item(hid: int):
    item = get_history(hid)
    if not item:
        raise HTTPException(status_code=404, detail="Not found")
    return item
'''
    open("main.py", "w", encoding="utf-8").write(m)
    ok = "save_history(problem.text" in m and "def history_item" in m
    print("main.py patched" if ok else "main.py NO CHANGE")