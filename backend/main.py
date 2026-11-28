from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from pipeline import run_pipeline
from tools import probe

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
        return run_pipeline(problem.text, problem.image)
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
