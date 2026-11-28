p = r"..\frontend\src\App.jsx"
s = open(p, encoding="utf-8").read()

if "runSandbox" in s:
    print("ALREADY DONE")
    raise SystemExit

# 1. state
s = s.replace(
    "  const [history, setHistory] = useState([])",
    "  const [history, setHistory] = useState([])\n"
    "  const [code, setCode] = useState('')\n"
    "  const [codeOut, setCodeOut] = useState(null)\n"
    "  const [running, setRunning] = useState(false)\n"
    "  const [codeOk, setCodeOk] = useState(false)",
    1,
)

# 2. reset on new solve
s = s.replace(
    "    setApprovals({})\n",
    "    setApprovals({})\n    setCodeOut(null)\n    setCodeOk(false)\n",
    1,
)

# 3. function
FN = """  async function runSandbox() {
    setRunning(true)
    setCodeOut(null)
    try {
      const res = await fetch(`${API}/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code }),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Run nahi hua')
      setCodeOut(data)
    } catch (e) {
      setError(String(e.message || e))
    } finally {
      setRunning(false)
    }
  }

  async function loadHistory() {"""
s = s.replace("  async function loadHistory() {", FN, 1)

# 4. card, shown only for coding problems, placed before the Verification card
CARD = """      {d && result?.analysis?.domain === 'coding' && (
        <Card title="5. Code Sandbox (fix chalakar verify karo)">
          <p className="muted">Fix kiya hua code yahan paste karo. Ye ek band Docker container mein chalega: internet nahi, 128 MB memory, 15 second limit.</p>
          <textarea value={code} onChange={(e) => { setCode(e.target.value); setCodeOk(false) }} rows={6} placeholder="print('hello')" style={{ fontFamily: 'monospace' }} />
          <label style={{ display: 'block', marginTop: 8 }}>
            <input type="checkbox" checked={codeOk} onChange={(e) => setCodeOk(e.target.checked)} /> Maine code padh liya hai, isse sandbox mein chalane ki permission deta hoon
          </label>
          <button onClick={runSandbox} disabled={running || !code.trim() || !codeOk}>
            {running ? 'Chal raha hai...' : 'Run in sandbox'}
          </button>
          {codeOut && (
            <div style={{ marginTop: 14 }}>
              <span className="badge" style={{ background: codeOut.exit_code === 0 ? '#166534' : '#991b1b', fontSize: 14, padding: '4px 12px' }}>
                {codeOut.timed_out ? 'Timeout' : codeOut.exit_code === 0 ? 'Passed (exit 0)' : 'Failed (exit ' + codeOut.exit_code + ')'}
              </span>
              {codeOut.stdout && <pre className="item" style={{ whiteSpace: 'pre-wrap' }}>{codeOut.stdout}</pre>}
              {codeOut.stderr && <pre className="item" style={{ whiteSpace: 'pre-wrap', color: '#ffb4b4' }}>{codeOut.stderr}</pre>}
            </div>
          )}
        </Card>
      )}

      {d && result?.measurement && !result.measurement.error && ("""
s = s.replace("      {d && result?.measurement && !result.measurement.error && (", CARD, 1)

open(p, "w", encoding="utf-8").write(s)
ok = "runSandbox" in s and "5. Code Sandbox" in s
print("patched" if ok else "NO CHANGE")