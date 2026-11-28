p = r"..\frontend\src\App.jsx"
s = open(p, encoding="utf-8").read()

if "stepRisk" in s:
    print("ALREADY DONE")
    raise SystemExit

# 1. state
s = s.replace(
    "  const [exhausted, setExhausted] = useState(false)",
    "  const [exhausted, setExhausted] = useState(false)\n  const [approvals, setApprovals] = useState({})",
    1,
)

# 2. reset on every new solve
s = s.replace(
    "    setFailed([])\n    setExhausted(false)\n",
    "    setFailed([])\n    setExhausted(false)\n    setApprovals({})\n",
    1,
)

# 3. risk helper
HELPER = """const RISKY_WORDS = ['delete', 'drop', 'remove', 'kill', 'restart', 'reboot', 'purge', 'nameserver', 'dns', 'overwrite', 'format', 'truncate', 'production', 'uninstall', 'reset', 'revoke', 'mita', 'hata']
const MEDIUM_WORDS = ['install', 'update', 'upgrade', 'change', 'modify', 'edit', 'enable', 'disable', 'configure', 'create', 'deploy', 'migrate', 'index', 'badal', 'add ', 'set ']
const RISK_COLOR = { safe: '#166534', medium: '#92400e', risky: '#991b1b' }

function stepRisk(text) {
  const t = String(text).toLowerCase()
  if (RISKY_WORDS.some((w) => t.includes(w))) return 'risky'
  if (MEDIUM_WORDS.some((w) => t.includes(w))) return 'medium'
  return 'safe'
}

const VERDICT = {"""
s = s.replace("const VERDICT = {", HELPER, 1)

# 4. pending count
s = s.replace(
    '  return (\n    <div className="page">',
    "  const pending = (d?.steps || []).filter((st, i) => stepRisk(st) !== 'safe' && !approvals[d.best_solution_id + '-' + i]).length\n\n"
    '  return (\n    <div className="page">',
    1,
)

# 5. steps list with approve / reject
OLD = "<ol>{d.steps?.map((s, i) => <li key={i}>{s}</li>)}</ol>"
NEW = """<div>
            {d.steps?.map((st, i) => {
              const risk = stepRisk(st)
              const key = d.best_solution_id + '-' + i
              const status = risk === 'safe' ? 'approved' : approvals[key]
              return (
                <div className="item" key={key}>
                  <span className="tag" style={{ background: RISK_COLOR[risk] }}>{risk}</span>
                  {i + 1}. {st}
                  {risk !== 'safe' && !status && (
                    <div style={{ marginTop: 8 }}>
                      <button onClick={() => setApprovals({ ...approvals, [key]: 'approved' })}>Approve</button>
                      <button style={{ marginLeft: 8, background: '#475569' }} onClick={() => setApprovals({ ...approvals, [key]: 'rejected' })}>Reject</button>
                    </div>
                  )}
                  {risk !== 'safe' && status && (
                    <p className="muted">{status === 'approved' ? 'Approved: ye step lagaya jayega' : 'Rejected: ye step skip hoga'}</p>
                  )}
                </div>
              )
            })}
          </div>"""
if OLD in s:
    s = s.replace(OLD, NEW, 1)
else:
    print("WARNING: steps list not found")

# 6. gate the verify button
s = s.replace("<button onClick={runVerify} disabled={verifying}>", "<button onClick={runVerify} disabled={verifying || pending > 0}>", 1)
s = s.replace(
    "compare karega.</p>",
    "compare karega.</p>\n          {pending > 0 && <p className=\"error\">Pehle {pending} step(s) ko Approve ya Reject karo, phir Verify chalega.</p>}",
    1,
)

open(p, "w", encoding="utf-8").write(s)
ok = "stepRisk" in s and "Approve" in s and "pending > 0" in s
print("patched" if ok else "NO CHANGE")