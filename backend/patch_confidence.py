p = r"..\frontend\src\App.jsx"
s = open(p, encoding="utf-8").read()

if "confLabel" in s:
    print("ALREADY DONE")
    raise SystemExit

CALC = """  const topProb = Math.max(0, ...causes.map((c) => c.probability || 0))
  const hasM = !!(result?.measurement && !result.measurement.error)
  const vScore = verify ? ({ verified: 1, partial: 0.5, not_improved: 0, failed: 0 }[verify.verdict] ?? 0.2) : 0.2
  const conf = Math.max(0, Math.round((0.3 * topProb + 0.2 * (hasM ? 1 : 0) + 0.5 * vScore - 0.05 * failed.length) * 100))
  const confLabel = conf >= 70 ? ['Zyada bharosa', '#166534'] : conf >= 40 ? ['Madhyam bharosa', '#92400e'] : ['Kam bharosa', '#991b1b']

  return (
    <div className="page">"""
s = s.replace("  return (\n    <div className=\"page\">", CALC, 1)

CARD = """      {d && (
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
        <Card title="4. Recommended Plan">"""
s = s.replace("      {d && (\n        <Card title=\"4. Recommended Plan\">", CARD, 1)

open(p, "w", encoding="utf-8").write(s)
print("patched" if "confLabel" in s and "Confidence Score" in s else "NO CHANGE")