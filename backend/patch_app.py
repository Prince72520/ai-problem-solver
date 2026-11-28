p = r"..\frontend\src\App.jsx"
s = open(p, encoding="utf-8").read()
s = s.replace("  const a = result?.analysis", "  const m = result?.measurement\n  const a = result?.analysis", 1)
CARD = """      {m && (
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

"""
s = s.replace("      {a && (", CARD + "      {a && (", 1)
open(p, "w", encoding="utf-8").write(s)
print("patched" if "Live Measurement" in s else "NO CHANGE")
