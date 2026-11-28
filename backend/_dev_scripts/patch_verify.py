src = open("main.py", encoding="utf-8").read()
src = src.replace("from pipeline import run_pipeline", "from pipeline import run_pipeline\nfrom tools import probe", 1)
src += '''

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
'''
open("main.py", "w", encoding="utf-8").write(src)
print("patched" if "def verify" in src else "NO CHANGE")
