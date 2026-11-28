import json
import os
import sys
import time

from pipeline import run_pipeline

CASES = [
    {"id": "c1", "domain": "coding", "keywords": ["pip install", "requests"],
     "problem": "Python mein ModuleNotFoundError: No module named requests aa raha hai, kaise theek karun?"},
    {"id": "c2", "domain": "coding", "keywords": ["index", "range", "len"],
     "problem": "Mere Python code mein IndexError: list index out of range aa raha hai jab main loop mein my_list[i+1] use karta hoon."},
    {"id": "c3", "domain": "coding", "keywords": ["none", "check"],
     "problem": "AttributeError: 'NoneType' object has no attribute 'get' aa raha hai mere Python code mein, kyun?"},
    {"id": "c4", "domain": "coding", "keywords": ["cors", "header"],
     "problem": "Mere React app se FastAPI backend ko fetch karte waqt browser mein CORS error aa raha hai."},
    {"id": "w1", "domain": "website_ops", "keywords": ["ttfb", "cache", "cdn", "server"],
     "problem": "Meri website https://example.com slow lag rahi hai, kya problem hai?"},
    {"id": "w2", "domain": "website_ops", "keywords": ["image", "compress", "cache", "cdn"],
     "problem": "Meri WordPress site ka homepage 6 second mein khulta hai, bahut saari badi images hain."},
    {"id": "w3", "domain": "website_ops", "keywords": ["log", "memory", "cpu", "restart"],
     "problem": "Meri website kabhi kabhi 502 Bad Gateway deti hai, Nginx aur Node par chal rahi hai."},
    {"id": "b1", "domain": "business", "keywords": ["customer", "price", "marketing", "competitor"],
     "problem": "Meri chhoti dukaan ki sales pichhle 3 mahine se gir rahi hai, kya karun?"},
    {"id": "b2", "domain": "business", "keywords": ["cost", "cash", "supplier", "margin"],
     "problem": "Mere restaurant ka monthly kharcha badh gaya hai par kamayi wahi hai, kharcha kaise kam karun?"},
    {"id": "s1", "domain": "study", "keywords": ["html", "javascript", "project", "practice"],
     "problem": "Mujhe React seekhna hai, kahan se shuru karun?"},
    {"id": "s2", "domain": "study", "keywords": ["revision", "timetable", "practice", "schedule"],
     "problem": "Mere exams 30 din mein hain aur mera syllabus adhura hai, kaise padhun?"},
    {"id": "p1", "domain": "personal", "keywords": ["sleep", "routine", "schedule", "alarm"],
     "problem": "Mujhe subah jaldi uthne mein bahut dikkat hoti hai, kya karun?"},
]

RESULTS_FILE = "eval_results.json"


def load():
    if os.path.exists(RESULTS_FILE):
        return json.load(open(RESULTS_FILE, encoding="utf-8"))
    return {}


def save(results):
    json.dump(results, open(RESULTS_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def run_case(case):
    t = time.time()
    try:
        r = run_pipeline(case["problem"])
        d = r.get("decision") or {}
        blob = json.dumps(d, ensure_ascii=False).lower()
        steps = d.get("steps") or []
        return {
            "ok": True,
            "domain_got": (r.get("analysis") or {}).get("domain"),
            "domain_ok": (r.get("analysis") or {}).get("domain") == case["domain"],
            "keyword_hit": any(k in blob for k in case["keywords"]),
            "n_steps": len(steps),
            "has_verification": bool(d.get("verification")),
            "has_sources": bool(r.get("sources")),
            "seconds": round(time.time() - t),
        }
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {str(e)[:150]}", "seconds": round(time.time() - t)}


def summarize(results):
    done = [results[c["id"]] for c in CASES if c["id"] in results]
    if not done:
        print("Koi result nahi.")
        return
    n = len(done)
    ok = [r for r in done if r["ok"]]
    pct = lambda x, base: round(100 * x / base) if base else 0
    lines = [
        "# Evaluation Results",
        "",
        f"Problems chalaye gaye: {n} / {len(CASES)}",
        "",
        "| Metric | Result |",
        "|---|---|",
        f"| Pipeline completion | {len(ok)}/{n} ({pct(len(ok), n)}%) |",
        f"| Domain accuracy | {sum(r['domain_ok'] for r in ok)}/{len(ok)} ({pct(sum(r['domain_ok'] for r in ok), len(ok))}%) |",
        f"| Expected keyword in plan | {sum(r['keyword_hit'] for r in ok)}/{len(ok)} ({pct(sum(r['keyword_hit'] for r in ok), len(ok))}%) |",
        f"| Plan has verification steps | {sum(r['has_verification'] for r in ok)}/{len(ok)} |",
        f"| Web sources attached | {sum(r['has_sources'] for r in ok)}/{len(ok)} |",
        f"| Average time per problem | {round(sum(r['seconds'] for r in done) / n)}s |",
        "",
        "| ID | Domain (expected -> got) | Completed | Keyword | Steps | Time |",
        "|---|---|---|---|---|---|",
    ]
    for c in CASES:
        r = results.get(c["id"])
        if not r:
            continue
        if r["ok"]:
            lines.append(f"| {c['id']} | {c['domain']} -> {r['domain_got']} | yes | {'yes' if r['keyword_hit'] else 'no'} | {r['n_steps']} | {r['seconds']}s |")
        else:
            lines.append(f"| {c['id']} | {c['domain']} | NO ({r['error']}) | - | - | {r['seconds']}s |")
    lines += [
        "",
        "Note: 'Expected keyword' ek rough proxy hai, plan ki asli sahi hone ki guarantee nahi.",
    ]
    text = "\n".join(lines)
    open("EVAL_RESULTS.md", "w", encoding="utf-8").write(text)
    print(text)


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else len(CASES)
    results = load()
    todo = [c for c in CASES if c["id"] not in results or not results[c["id"]].get("ok")][:limit]
    print(f"{len(todo)} problems chalane hain (baaki pehle se ho chuke hain).")
    for i, c in enumerate(todo):
        print(f"\n=== {c['id']}: {c['problem'][:60]} ===", flush=True)
        results[c["id"]] = run_case(c)
        save(results)
        print("->", results[c["id"]], flush=True)
        if i < len(todo) - 1:
            time.sleep(20)
    summarize(results)