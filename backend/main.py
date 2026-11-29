from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import os

from pipeline import run_pipeline as _classic_pipeline


def run_pipeline(problem, image=None):
    if os.getenv("USE_LANGGRAPH") == "1":
        from graph import run_graph
        return run_graph(problem, image)
    return _classic_pipeline(problem, image)

from tools import probe
from sandbox import run_python
from db import save_history, list_history, get_history

app = FastAPI(title="AI Problem Solver")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Problem(BaseModel):
    text: str
    image: str | None = None


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/solve")
def solve(problem: Problem):
    try:
        result = run_pipeline(problem.text, problem.image)
        result["id"] = save_history(problem.text, result)
        return result
    except Exception as e:
        print(f"[ERROR] {type(e).__name__}: {str(e)[:500]}", flush=True)
        raise HTTPException(status_code=502, detail=f"Pipeline failed: {e}")



class VerifyRequest(BaseModel):
    url: str
    before: dict | None = None


@app.post("/verify")
def verify(req: VerifyRequest):
    after = probe(req.url)
    before = req.before or {}
    verdict = "unverified"
    improvement = None
    b, a = before.get("avg_seconds"), after.get("avg_seconds")
    if after.get("error") or (after.get("status") or 0) >= 400:
        verdict = "failed"
    elif b and a:
        improvement = round((b - a) / b * 100)
        if improvement >= 30:
            verdict = "verified"
        elif improvement >= 10:
            verdict = "partial"
        else:
            verdict = "not_improved"
    return {"before": before, "after": after, "improvement_pct": improvement, "verdict": verdict}


import json as _json
from pipeline import ask_json


class NextRequest(BaseModel):
    problem: str
    analysis: dict
    root_causes: dict
    solutions: dict
    failed_ids: list[int]
    verification: dict


@app.post("/next_solution")
def next_solution(req: NextRequest):
    try:
        remaining = [s for s in req.solutions.get("solutions", []) if s.get("id") not in req.failed_ids]
        if not remaining:
            return {"exhausted": True}
        decision = ask_json(
            "You are the self-correction agent. The previous fix did NOT work, see the verification evidence. "
            "Choose the best solution ONLY from remaining_solutions and write a new plan that avoids the earlier mistake. JSON schema: "
            '{"best_solution_id": 1, "reasoning": "why this one, and why the earlier fix failed", '
            '"steps": ["step 1", "step 2"], '
            '"verification": ["measurable check"], '
            '"if_it_fails": "fallback plan"}',
            _json.dumps({
                "problem": req.problem,
                "analysis": req.analysis,
                "root_causes": req.root_causes,
                "remaining_solutions": remaining,
                "failed_solution_ids": req.failed_ids,
                "verification_evidence": req.verification,
            }),
        )
        return {"exhausted": False, "decision": decision}
    except Exception as e:
        print(f"[ERROR] {type(e).__name__}: {str(e)[:500]}", flush=True)
        raise HTTPException(status_code=502, detail=f"Self-correction failed: {e}")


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


class RunRequest(BaseModel):
    code: str


@app.post("/run")
def run_code(req: RunRequest):
    if len(req.code) > 20000:
        raise HTTPException(status_code=400, detail="Code bahut lamba hai (max 20000 characters)")
    return run_python(req.code)


import contextvars
import json
import queue
import threading

from fastapi.responses import StreamingResponse
from pipeline import PROGRESS


@app.post("/solve_stream")
def solve_stream(problem: Problem):
    q = queue.Queue()
    ctx = contextvars.copy_context()

    def worker():
        PROGRESS.set(q.put)
        try:
            result = run_pipeline(problem.text, problem.image)
            result["id"] = save_history(problem.text, result)
            q.put({"type": "done", "result": result})
        except Exception as e:
            print(f"[ERROR] {type(e).__name__}: {str(e)[:500]}", flush=True)
            q.put({"type": "error", "message": f"{type(e).__name__}: {str(e)[:300]}"})
        q.put(None)

    threading.Thread(target=ctx.run, args=(worker,), daemon=True).start()

    def gen():
        while True:
            item = q.get()
            if item is None:
                break
            yield "data: " + json.dumps(item, ensure_ascii=False) + "\n\n"

    return StreamingResponse(
        gen(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


import os as _os

from fastapi import Request
from fastapi.responses import JSONResponse


@app.middleware("http")
async def access_gate(request: Request, call_next):
    code = _os.getenv("ACCESS_CODE")
    open_paths = ("/health", "/docs", "/openapi.json")
    if code and request.method != "OPTIONS" and request.url.path not in open_paths:
        if request.headers.get("x-access-code") != code:
            return JSONResponse(
                {"detail": "Access code galat ya missing"},
                status_code=401,
                headers={"Access-Control-Allow-Origin": "*"},
            )
    return await call_next(request)
