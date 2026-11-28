p = r"..\frontend\src\App.jsx"
s = open(p, encoding="utf-8").read()

if "loadHistory" in s:
    print("ALREADY DONE")
    raise SystemExit

# 1. state
s = s.replace(
    "  const [approvals, setApprovals] = useState({})",
    "  const [approvals, setApprovals] = useState({})\n"
    "  const [showHistory, setShowHistory] = useState(false)\n"
    "  const [history, setHistory] = useState([])",
    1,
)

# 2. functions
FN = """  async function loadHistory() {
    try {
      const res = await fetch(`${API}/history`)
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'History load nahi hui')
      setHistory(data)
      setShowHistory(true)
    } catch (e) {
      setError(String(e.message || e))
    }
  }

  async function openHistory(id) {
    try {
      const res = await fetch(`${API}/history/${id}`)
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Entry nahi mili')
      setText(data.problem.trim())
      setResult({ ...data.result, id })
      setVerify(null)
      setOverride(null)
      setFailed([])
      setExhausted(false)
      setApprovals({})
      setError('')
      setShowHistory(false)
      window.scrollTo({ top: 0, behavior: 'smooth' })
    } catch (e) {
      setError(String(e.message || e))
    }
  }

  async function runVerify() {"""
s = s.replace("  async function runVerify() {", FN, 1)

# 3. panel + button, placed just before the error box
PANEL = """      <div style={{ marginTop: 10 }}>
        <button style={{ background: '#475569' }} onClick={() => (showHistory ? setShowHistory(false) : loadHistory())}>
          {showHistory ? 'History chhupao' : 'Purani problems dekho'}
        </button>
      </div>

      {showHistory && (
        <Card title="History (click karke wapas kholo)">
          {history.length === 0 && <p className="muted">Abhi koi problem save nahi hui.</p>}
          {history.map((h) => (
            <div className="item" key={h.id} style={{ cursor: 'pointer' }} onClick={() => openHistory(h.id)}>
              <span className="tag">{h.domain || 'other'}</span>
              <strong>{h.problem.trim()}</strong>
              <p className="muted">{h.summary}</p>
              <p className="muted">{new Date(h.created_at).toLocaleString()}</p>
            </div>
          ))}
        </Card>
      )}

      {error && <div className="error">{error}</div>}"""
s = s.replace("      {error && <div className=\"error\">{error}</div>}", PANEL, 1)

open(p, "w", encoding="utf-8").write(s)
ok = "loadHistory" in s and "Purani problems dekho" in s
print("patched" if ok else "NO CHANGE")