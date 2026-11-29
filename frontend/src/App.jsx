import { useState } from 'react'
import VoiceButton from './VoiceButton'

const API = '/api'

const _fetch = window.fetch.bind(window)
window.fetch = async (url, opts = {}) => {
  if (String(url).startsWith(API)) {
    const code = localStorage.getItem('ac') || window.prompt('Access code daalo:') || ''
    localStorage.setItem('ac', code)
    opts = { ...opts, headers: { ...(opts.headers || {}), 'x-access-code': code } }
    const res = await _fetch(url, opts)
    if (res.status === 401) localStorage.removeItem('ac')
    return res
  }
  return _fetch(url, opts)
}

const RISKY_WORDS = ['delete', 'drop', 'remove', 'kill', 'restart', 'reboot', 'purge', 'nameserver', 'dns', 'overwrite', 'format', 'truncate', 'production', 'uninstall', 'reset', 'revoke', 'mita', 'hata']
const MEDIUM_WORDS = ['install', 'update', 'upgrade', 'change', 'modify', 'edit', 'enable', 'disable', 'configure', 'create', 'deploy', 'migrate', 'index', 'badal', 'add ', 'set ']
const RISK_COLOR = { safe: '#166534', medium: '#92400e', risky: '#991b1b' }

function stepRisk(text) {
  const t = String(text).toLowerCase()
  if (RISKY_WORDS.some((w) => t.includes(w))) return 'risky'
  if (MEDIUM_WORDS.some((w) => t.includes(w))) return 'medium'
  return 'safe'
}

const STAGE_LABEL = {
  '0/4 measure website': 'Website measure ho rahi hai',
  '0/4 web search': 'Web search',
  '0/4 screenshot': 'Screenshot padha ja raha hai',
  '1/4 analyze': 'Problem samjhi ja rahi hai',
  '2/4 root cause': 'Root causes dhundhe ja rahe hain',
  '3/4 solutions': 'Solutions ban rahe hain',
  '4/4 decision': 'Best plan ban raha hai',
}

const VERDICT = {
  verified: ['Verified: fix kaam kiya', '#166534'],
  partial: ['Thoda sudhar hua', '#92400e'],
  not_improved: ['Sudhar nahi dikha', '#991b1b'],
  failed: ['Site abhi error de rahi hai', '#991b1b'],
  unverified: ['Verify nahi ho paya', '#475569'],
}

function Card({ title, children }) {
  return (
    <section className="card">
      <h2>{title}</h2>
      {children}
    </section>
  )
}

export default function App() {
  const [text, setText] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const [image, setImage] = useState('')
  const [verify, setVerify] = useState(null)
  const [verifying, setVerifying] = useState(false)
  const [override, setOverride] = useState(null)
  const [failed, setFailed] = useState([])
  const [retrying, setRetrying] = useState(false)
  const [exhausted, setExhausted] = useState(false)
  const [approvals, setApprovals] = useState({})
  const [showHistory, setShowHistory] = useState(false)
  const [history, setHistory] = useState([])
  const [progress, setProgress] = useState([])
  const [code, setCode] = useState('')
  const [codeOut, setCodeOut] = useState(null)
  const [running, setRunning] = useState(false)
  const [codeOk, setCodeOk] = useState(false)

  function pick(file) {
    if (!file) return
    if (file.size > 4000000) {
      setError('Image 4MB se choti rakho')
      return
    }
    const r = new FileReader()
    r.onload = () => setImage(r.result)
    r.readAsDataURL(file)
  }

  async function nextSolution() {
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

  async function runSandbox() {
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

  async function loadHistory() {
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
    setCodeOut(null)
    setCodeOk(false)
      setError('')
      setShowHistory(false)
      window.scrollTo({ top: 0, behavior: 'smooth' })
    } catch (e) {
      setError(String(e.message || e))
    }
  }

  async function runVerify() {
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

  async function solveStream() {
    if (!text.trim() && !image) return
    setLoading(true)
    setError('')
    setResult({})
    setVerify(null)
    setOverride(null)
    setFailed([])
    setExhausted(false)
    setApprovals({})
    setCodeOut(null)
    setCodeOk(false)
    setProgress([])
    const KEYS = {
      '0/4 measure website': 'measurement',
      '1/4 analyze': 'analysis',
      '2/4 root cause': 'root_causes',
      '3/4 solutions': 'solutions',
      '4/4 decision': 'decision',
    }
    function handle(ev) {
      if (ev.type === 'stage' && ev.status === 'start') {
        setProgress((p) => [...p.filter((x) => x.name !== ev.name), { name: ev.name, status: 'running' }])
      } else if (ev.type === 'stage' && ev.status === 'done') {
        setProgress((p) => p.map((x) => (x.name === ev.name ? { ...x, status: 'done', seconds: ev.seconds } : x)))
        if (KEYS[ev.name]) setResult((r) => ({ ...r, [KEYS[ev.name]]: ev.data }))
        if (ev.name === '0/4 web search' && Array.isArray(ev.data)) {
          setResult((r) => ({ ...r, sources: ev.data.map((x) => ({ title: x.title, url: x.url })) }))
        }
      } else if (ev.type === 'specialist') {
        setResult((r) => ({ ...r, specialist: ev.name }))
      } else if (ev.type === 'note') {
        setProgress((p) => [...p, { name: ev.text, status: 'note' }])
      } else if (ev.type === 'done') {
        setResult(ev.result)
      } else if (ev.type === 'error') {
        setError(ev.message)
      }
    }
    try {
      const res = await fetch(`${API}/solve_stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, image: image || null }),
      })
      if (!res.ok || !res.body) throw new Error('Stream shuru nahi hua')
      const reader = res.body.getReader()
      const dec = new TextDecoder()
      let buf = ''
      while (true) {
        const { value, done } = await reader.read()
        if (done) break
        buf += dec.decode(value, { stream: true })
        const parts = buf.split('\n\n')
        buf = parts.pop()
        for (const part of parts) {
          if (part.startsWith('data: ')) handle(JSON.parse(part.slice(6)))
        }
      }
    } catch (e) {
      setError(String(e.message || e))
    } finally {
      setLoading(false)
    }
  }

  async function solve() {
    if (!text.trim() && !image) return
    setLoading(true)
    setError('')
    setResult(null)
    setVerify(null)
    setOverride(null)
    setFailed([])
    setExhausted(false)
    setApprovals({})
    try {
      const res = await fetch(`${API}/solve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, image: image || null }),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Request failed')
      setResult(data)
    } catch (e) {
      setError(String(e.message || e))
    } finally {
      setLoading(false)
    }
  }

  const m = result?.measurement
  const a = result?.analysis
  const causes = result?.root_causes?.hypotheses || []
  const sols = result?.solutions?.solutions || []
  const d = override || result?.decision
  const best = sols.find((s) => s.id === d?.best_solution_id)

  const topProb = Math.max(0, ...causes.map((c) => c.probability || 0))
  const hasM = !!(result?.measurement && !result.measurement.error)
  const vScore = verify ? ({ verified: 1, partial: 0.5, not_improved: 0, failed: 0 }[verify.verdict] ?? 0.2) : 0.2
  const conf = Math.max(0, Math.round((0.3 * topProb + 0.2 * (hasM ? 1 : 0) + 0.5 * vScore - 0.05 * failed.length) * 100))
  const confLabel = conf >= 70 ? ['Zyada bharosa', '#166534'] : conf >= 40 ? ['Madhyam bharosa', '#92400e'] : ['Kam bharosa', '#991b1b']

  const pending = (d?.steps || []).filter((st, i) => stepRisk(st) !== 'safe' && !approvals[d.best_solution_id + '-' + i]).length

  return (
    <div className="page">
      <h1>AI Problem Solver</h1>
      <p className="sub">Apni problem likho, AI root cause, solutions aur plan dega.</p>

      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Jaise: Meri website suddenly slow ho gayi hai..."
        rows={4}
      />
      <div className='upload'>
        <label>Screenshot daalo (optional) <input type='file' accept='image/*' onChange={(e) => pick(e.target.files[0])} /></label>
        {image && <img src={image} alt='preview' />}
      </div>
      <VoiceButton onText={(t) => setText((prev) => (prev ? prev + ' ' : '') + t)} />
      <button onClick={solveStream} disabled={loading}>
        {loading ? 'AI soch raha hai... (20-40 sec)' : 'Solve karo'}
      </button>

      <div style={{ marginTop: 10 }}>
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

      {error && <div className="error">{error}</div>}

      {progress.length > 0 && (
        <Card title="Live Progress">
          {progress.map((p, i) => (
            <p key={i} className="muted">
              {p.status === 'done' ? '[OK]' : p.status === 'running' ? '[...]' : '[i]'} {STAGE_LABEL[p.name] || p.name}
              {p.seconds ? ' (' + p.seconds + 's)' : ''}
            </p>
          ))}
        </Card>
      )}

      {m && (
        <Card title="0. Live Measurement (AI ne khud check kiya)">
          {m.error ? (
            <p>Error: {m.error}</p>
          ) : (
            <p>
              <span className="tag">status {m.status}</span>
              <span className="tag">avg {m.avg_seconds}s</span>
              <span className="tag">max {m.max_seconds}s</span>
              <span className="tag">{m.size_kb} KB</span>
            </p>
          )}
          <p className="muted">{m.url}</p>
        </Card>
      )}

      {a && (
        <Card title="1. Problem Analysis">
          <p>
            <span className="tag">{a.domain}</span>
            {result?.specialist && <span className="tag" style={{ background: '#1d4ed8' }}>{result.specialist}</span>}
            <span className="tag">risk: {a.risk}</span>
          </p>
          <p>{a.summary}</p>
          {a.missing_info?.length > 0 && (
            <>
              <h3>AI ko ye jaanna hai</h3>
              <ul>{a.missing_info.map((q, i) => <li key={i}>{q}</li>)}</ul>
            </>
          )}
        </Card>
      )}

      {result?.sources?.length > 0 && (
        <Card title="Web Sources (live search)">
          <ul>
            {result.sources.map((x, i) => (
              <li key={i}>
                <a href={x.url} target="_blank" rel="noreferrer" style={{ color: '#7cb3ff' }}>{(x.title || x.url).slice(0, 80)}</a>
              </li>
            ))}
          </ul>
        </Card>
      )}

      {causes.length > 0 && (
        <Card title="2. Root Causes">
          {causes.map((c, i) => (
            <div className="item" key={i}>
              <strong>{c.cause}</strong>
              <span className="prob">{Math.round((c.probability || 0) * 100)}%</span>
              <p>{c.evidence}</p>
              <p className="muted">Check: {c.how_to_check}</p>
            </div>
          ))}
        </Card>
      )}

      {sols.length > 0 && (
        <Card title="3. Possible Solutions">
          <div className="grid">
            {sols.map((s) => (
              <div className={'item' + (s.id === d?.best_solution_id ? ' best' : '')} key={s.id}>
                <strong>{s.title}</strong>
                {s.id === d?.best_solution_id && <span className="badge">Best</span>}
                <p>{s.description}</p>
                <p className="muted">Effort: {s.effort} | Risk: {s.risk}</p>
                <ul>{s.pros?.map((p, i) => <li key={'p' + i}>+ {p}</li>)}</ul>
                <ul>{s.cons?.map((p, i) => <li key={'c' + i}>- {p}</li>)}</ul>
              </div>
            ))}
          </div>
        </Card>
      )}

      {d && (
        <Card title="Confidence Score">
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <span style={{ fontSize: 32, fontWeight: 700 }}>{conf}%</span>
            <span className="badge" style={{ background: confLabel[1], fontSize: 14, padding: '4px 12px' }}>{confLabel[0]}</span>
          </div>
          <div style={{ height: 8, borderRadius: 4, background: '#2a3340', margin: '10px 0' }}>
            <div style={{ width: conf + '%', height: 8, borderRadius: 4, background: confLabel[1] }} />
          </div>
          <ul className="muted">
            <li>Root cause probability: {Math.round(topProb * 100)}% (weight 30%)</li>
            <li>Live measurement: {hasM ? 'haan, asli data tha' : 'nahi, sirf andaaza'} (weight 20%)</li>
            <li>Verification: {verify ? verify.verdict : 'abhi nahi hua'} (weight 50%)</li>
            <li>Fail hue attempts: {failed.length} (har fail par -5%)</li>
          </ul>
          {!verify && <p className="muted">Fix verify hone se pehle score 60% se upar nahi ja sakta. Verify karo.</p>}
        </Card>
      )}

      {d && (
        <Card title="4. Recommended Plan">
          {best && <h3>{best.title}</h3>}
          <p>{d.reasoning}</p>
          <h3>Steps</h3>
          <div>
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
          </div>
          <h3>Verify kaise karein</h3>
          <ul>{d.verification?.map((s, i) => <li key={i}>{s}</li>)}</ul>
          <h3>Agar fail ho jaye</h3>
          <p>{d.if_it_fails}</p>
        </Card>
      )}
      {d && result?.analysis?.domain === 'coding' && (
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

      {d && result?.measurement && !result.measurement.error && (
        <Card title="5. Verification (fix ke baad)">
          <p className="muted">Plan ke steps lagane ke baad ye button dabao. AI dobara website measure karke compare karega.</p>
          {pending > 0 && <p className="error">Pehle {pending} step(s) ko Approve ya Reject karo, phir Verify chalega.</p>}
          <button onClick={runVerify} disabled={verifying || pending > 0}>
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
          {verify && ['not_improved', 'failed', 'partial'].includes(verify.verdict) && (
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
}



