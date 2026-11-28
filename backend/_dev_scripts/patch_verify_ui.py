p = r"..\frontend\src\App.jsx"
s = open(p, encoding="utf-8").read()

if "runVerify" in s:
    print("ALREADY DONE")
    raise SystemExit

s = s.replace("  const [image, setImage] = useState('')", "  const [image, setImage] = useState('')\n  const [verify, setVerify] = useState(null)\n  const [verifying, setVerifying] = useState(false)", 1)

FN = """  async function runVerify() {
    if (!result?.measurement) return
    setVerifying(true)
    setVerify(null)
    try {
      const res = await fetch(`${API}/verify`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: result.measurement.url, before: result.measurement }),
      })
      setVerify(await res.json())
    } catch (e) {
      setError(String(e.message || e))
    } finally {
      setVerifying(false)
    }
  }

  async function solve() {"""
s = s.replace("  async function solve() {", FN, 1)
s = s.replace("    setResult(null)\n", "    setResult(null)\n    setVerify(null)\n", 1)

LABELS = """const VERDICT = {
  verified: ['Verified: fix kaam kiya', '#166534'],
  partial: ['Thoda sudhar hua', '#92400e'],
  not_improved: ['Sudhar nahi dikha', '#991b1b'],
  failed: ['Site abhi error de rahi hai', '#991b1b'],
  unverified: ['Verify nahi ho paya', '#475569'],
}

function Card("""
s = s.replace("function Card(", LABELS, 1)

CARD = """      {d && result?.measurement && !result.measurement.error && (
        <Card title="5. Verification (fix ke baad)">
          <p className="muted">Plan ke steps lagane ke baad ye button dabao. AI dobara website measure karke compare karega.</p>
          <button onClick={runVerify} disabled={verifying}>
            {verifying ? 'Measure ho raha hai...' : 'Verify karo'}
          </button>
          {verify && (
            <div style={{ marginTop: 14 }}>
              <span className="badge" style={{ background: VERDICT[verify.verdict]?.[1], fontSize: 14, padding: '4px 12px' }}>
                {VERDICT[verify.verdict]?.[0]}
              </span>
              <div className="grid" style={{ marginTop: 12 }}>
                <div className="item">
                  <strong>Before</strong>
                  <p>avg {verify.before?.avg_seconds}s | max {verify.before?.max_seconds}s</p>
                </div>
                <div className="item">
                  <strong>After</strong>
                  <p>avg {verify.after?.avg_seconds}s | max {verify.after?.max_seconds}s</p>
                  {verify.improvement_pct !== null && (
                    <p className="muted">Badlav: {verify.improvement_pct}% {verify.improvement_pct >= 0 ? 'tez' : 'dheema'}</p>
                  )}
                </div>
              </div>
            </div>
          )}
        </Card>
      )}
    </div>
  )
}"""
end = "    </div>\n  )\n}"
idx = s.rfind(end)
s = s[:idx] + CARD + s[idx + len(end):]

open(p, "w", encoding="utf-8").write(s)
print("patched" if "runVerify" in s and "5. Verification" in s else "NO CHANGE")