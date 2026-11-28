import { useState } from 'react'
import VoiceButton from './VoiceButton'

const API = 'http://127.0.0.1:8000'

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

  async function solve() {
    if (!text.trim() && !image) return
    setLoading(true)
    setError('')
    setResult(null)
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
  const d = result?.decision
  const best = sols.find((s) => s.id === d?.best_solution_id)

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
      <button onClick={solve} disabled={loading}>
        {loading ? 'AI soch raha hai... (20-40 sec)' : 'Solve karo'}
      </button>

      {error && <div className="error">{error}</div>}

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
        <Card title="4. Recommended Plan">
          {best && <h3>{best.title}</h3>}
          <p>{d.reasoning}</p>
          <h3>Steps</h3>
          <ol>{d.steps?.map((s, i) => <li key={i}>{s}</li>)}</ol>
          <h3>Verify kaise karein</h3>
          <ul>{d.verification?.map((s, i) => <li key={i}>{s}</li>)}</ul>
          <h3>Agar fail ho jaye</h3>
          <p>{d.if_it_fails}</p>
        </Card>
      )}
    </div>
  )
}


