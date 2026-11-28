from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from pipeline import run_pipeline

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

