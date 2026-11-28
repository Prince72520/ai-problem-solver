import re

# ---------- pipeline.py ----------
pp = "pipeline.py"
s = open(pp, encoding="utf-8").read()
if "PROGRESS = contextvars" in s:
    print("pipeline ALREADY DONE")
else:
    NEW_STAGE = '''import contextvars

PROGRESS = contextvars.ContextVar("PROGRESS", default=None)


def emit(event: dict):
    cb = PROGRESS.get()
    if cb:
        cb(event)


def stage(name: str, fn, *args):
    t = time.time()
    print(f"[pipeline] {name} ...", flush=True)
    emit({"type": "stage", "name": name, "status": "start"})
    out = fn(*args)
    secs = round(time.time() - t, 1)
    print(f"[pipeline] {name} done in {secs}s", flush=True)
    emit({"type": "stage", "name": name, "status": "done", "seconds": secs, "data": out})
    return out
'''
    s = re.sub(r"def stage\(.*?\n    return out\n", lambda m: NEW_STAGE, s, count=1, flags=re.S)
    s = s.replace(
        '    print(f"[pipeline] routed to: {spec_name}", flush=True)\n',
        '    print(f"[pipeline] routed to: {spec_name}", flush=True)\n'
        '    emit({"type": "specialist", "name": spec_name})\n',
        1,
    )
    s = s.replace(
        'print(f"[pipeline] {model} busy, {wait}s baad dobara try...", flush=True)',
        'print(f"[pipeline] {model} busy, {wait}s baad dobara try...", flush=True); '
        'emit({"type": "note", "text": f"Gemini busy hai, {wait}s baad dobara try ho raha hai..."})',
        1,
    )
    open(pp, "w", encoding="utf-8").write(s)
    ok = "PROGRESS = contextvars" in s and '"type": "specialist"' in s
    print("pipeline patched" if ok else "pipeline NO CHANGE")

# ---------- main.py ----------
mp = "main.py"
m = open(mp, encoding="utf-8").read()
if "solve_stream" in m:
    print("main ALREADY DONE")
else:
    m += r'''

import contextvars
import json
import queue
import threading

from fastapi.responses import StreamingResponse
from pipeline import PROGRESS


@app.post("/solve_stream")
def solve_stream(problem: Problem):
    q = queue.Queue()
    ctx = contextvars.copy_context()

    def worker():
        PROGRESS.set(q.put)
        try:
            result = run_pipeline(problem.text, problem.image)
            result["id"] = save_history(problem.text, result)
            q.put({"type": "done", "result": result})
        except Exception as e:
            print(f"[ERROR] {type(e).__name__}: {str(e)[:500]}", flush=True)
            q.put({"type": "error", "message": f"{type(e).__name__}: {str(e)[:300]}"})
        q.put(None)

    threading.Thread(target=ctx.run, args=(worker,), daemon=True).start()

    def gen():
        while True:
            item = q.get()
            if item is None:
                break
            yield "data: " + json.dumps(item, ensure_ascii=False) + "\n\n"

    return StreamingResponse(
        gen(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
'''
    open(mp, "w", encoding="utf-8").write(m)
    print("main patched" if "def solve_stream" in m else "main NO CHANGE")

# ---------- App.jsx ----------
p = r"..\frontend\src\App.jsx"
a = open(p, encoding="utf-8").read()
if "solveStream" in a:
    print("frontend ALREADY DONE")
else:
    a = a.replace(
        "  const [history, setHistory] = useState([])",
        "  const [history, setHistory] = useState([])\n  const [progress, setProgress] = useState([])",
        1,
    )

    LABELS = r"""const STAGE_LABEL = {
  '0/4 measure website': 'Website measure ho rahi hai',
  '0/4 web search': 'Web search',
  '0/4 screenshot': 'Screenshot padha ja raha hai',
  '1/4 analyze': 'Problem samjhi ja rahi hai',
  '2/4 root cause': 'Root causes dhundhe ja rahe hain',
  '3/4 solutions': 'Solutions ban rahe hain',
  '4/4 decision': 'Best plan ban raha hai',
}

const VERDICT = {"""
    a = a.replace("const VERDICT = {", LABELS, 1)

    FN = r"""  async function solveStream() {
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

  async function solve() {"""
    a = a.replace("  async function solve() {", FN, 1)
    a = a.replace("onClick={solve}", "onClick={solveStream}", 1)

    CARD = r"""      {progress.length > 0 && (
        <Card title="Live Progress">
          {progress.map((p, i) => (
            <p key={i} className="muted">
              {p.status === 'done' ? '[OK]' : p.status === 'running' ? '[...]' : '[i]'} {STAGE_LABEL[p.name] || p.name}
              {p.seconds ? ' (' + p.seconds + 's)' : ''}
            </p>
          ))}
        </Card>
      )}

      {m && ("""
    a = a.replace("      {m && (", CARD, 1)

    open(p, "w", encoding="utf-8").write(a)
    ok = "solveStream" in a and "Live Progress" in a and "onClick={solveStream}" in a
    print("frontend patched" if ok else "frontend NO CHANGE")