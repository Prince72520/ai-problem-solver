# ---------- BACKEND: /next_solution ----------
mp = "main.py"
m = open(mp, encoding="utf-8").read()
if "next_solution" not in m:
    m += '''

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
'''
    open(mp, "w", encoding="utf-8").write(m)
    print("backend patched")
else:
    print("backend ALREADY DONE")

# ---------- FRONTEND ----------
p = r"..\frontend\src\App.jsx"
s = open(p, encoding="utf-8").read()
if "nextSolution" in s:
    print("frontend ALREADY DONE")
    raise SystemExit

s = s.replace(
    "  const [verifying, setVerifying] = useState(false)",
    "  const [verifying, setVerifying] = useState(false)\n"
    "  const [override, setOverride] = useState(null)\n"
    "  const [failed, setFailed] = useState([])\n"
    "  const [retrying, setRetrying] = useState(false)\n"
    "  const [exhausted, setExhausted] = useState(false)",
    1,
)
s = s.replace("const d = result?.decision", "const d = override || result?.decision", 1)
s = s.replace(
    "    setResult(null)\n    setVerify(null)\n",
    "    setResult(null)\n    setVerify(null)\n    setOverride(null)\n    setFailed([])\n    setExhausted(false)\n",
    1,
)

FN = """  async function nextSolution() {
    const failedIds = [...failed, d?.best_solution_id]
    setRetrying(true)
    setError('')
    try {
      const res = await fetch(`${API}/next_solution`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          problem: text,
          analysis: result.analysis,
          root_causes: result.root_causes,
          solutions: result.solutions,
          failed_ids: failedIds,
          verification: verify,
        }),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Request failed')
      setFailed(failedIds)
      if (data.exhausted) {
        setExhausted(true)
      } else {
        setOverride(data.decision)
        setVerify(null)
      }
    } catch (e) {
      setError(String(e.message || e))
    } finally {
      setRetrying(false)
    }
  }

  async function runVerify() {"""
s = s.replace("  async function runVerify() {", FN, 1)

BTN = """          {verify && ['not_improved', 'failed', 'partial'].includes(verify.verdict) && (
            exhausted ? (
              <p className="error">Saare solutions try ho chuke hain. Is problem ke liye expert ya aur jaankari chahiye.</p>
            ) : (
              <div style={{ marginTop: 14 }}>
                <p className="muted">Fix kaam nahi kiya? AI agla best solution chunega.</p>
                <button onClick={nextSolution} disabled={retrying}>
                  {retrying ? 'AI naya plan bana raha hai...' : 'Agla solution try karo (attempt ' + (failed.length + 2) + ')'}
                </button>
              </div>
            )
          )}
        </Card>
      )}
    </div>
  )
}"""
end = "        </Card>\n      )}\n    </div>\n  )\n}"
idx = s.rfind(end)
s = s[:idx] + BTN + s[idx + len(end):]

open(p, "w", encoding="utf-8").write(s)
print("frontend patched" if "nextSolution" in s and "Agla solution" in s else "frontend NO CHANGE")