# ---------- BACKEND: pipeline.py ----------
pp = "pipeline.py"
src = open(pp, encoding="utf-8").read()

if "SPECIALISTS" in src:
    print("backend ALREADY DONE")
else:
    SPEC = '''
SPECIALISTS = {
    "coding": (
        "Code Debugging Agent",
        "Read the error or stack trace carefully. Prefer the smallest possible fix. Give exact commands or code. "
        "Verification means re-running the failing command or tests.",
    ),
    "website_ops": (
        "Website Ops Agent",
        "Use any measured numbers (status, avg and max time, size). Think about TTFB, caching, server load, "
        "database and third-party scripts. Prefer low-risk checks before changes.",
    ),
    "business": (
        "Business Agent",
        "State your assumptions clearly. Think about cost, benefit, risk and metrics. "
        "Give options with trade-offs and a measurable success metric.",
    ),
    "study": (
        "Learning Agent",
        "Explain simply with an example. Give a short practice plan and what to learn first. Keep steps beginner friendly.",
    ),
    "personal": (
        "Personal Agent",
        "Give practical, low-effort steps as a checklist. Mention when to ask a professional.",
    ),
}


def specialist_for(analysis: dict):
    return SPECIALISTS.get((analysis or {}).get("domain"), ("General Agent", "Give practical, step by step advice."))

'''
    src = src.replace("\ndef run_pipeline_text", SPEC + "\ndef run_pipeline_text", 1)
    src = src.replace(
        '    analysis = stage("1/4 analyze", analyze, problem)\n',
        '    analysis = stage("1/4 analyze", analyze, problem)\n'
        '    spec_name, spec_rules = specialist_for(analysis)\n'
        '    print(f"[pipeline] routed to: {spec_name}", flush=True)\n'
        '    problem = f"[You are the {spec_name}. {spec_rules}]\\n\\n" + problem\n',
        1,
    )
    src = src.replace(
        '    return {"analysis": analysis, "root_causes": rca, "solutions": sols, "decision": decision}',
        '    return {"analysis": analysis, "root_causes": rca, "solutions": sols, "decision": decision, "specialist": spec_name}',
        1,
    )
    open(pp, "w", encoding="utf-8").write(src)
    ok = "specialist_for(analysis)" in src and '"specialist": spec_name' in src
    print("backend patched" if ok else "backend NO CHANGE")

# ---------- FRONTEND: App.jsx ----------
p = r"..\frontend\src\App.jsx"
s = open(p, encoding="utf-8").read()
if "result?.specialist" in s:
    print("frontend ALREADY DONE")
else:
    s = s.replace(
        '<span className="tag">{a.domain}</span>',
        '<span className="tag">{a.domain}</span>\n            {result?.specialist && <span className="tag" style={{ background: \'#1d4ed8\' }}>{result.specialist}</span>}',
        1,
    )
    open(p, "w", encoding="utf-8").write(s)
    print("frontend patched" if "result?.specialist" in s else "frontend NO CHANGE")