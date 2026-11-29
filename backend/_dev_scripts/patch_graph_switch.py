m = open("main.py", encoding="utf-8").read()

if "USE_LANGGRAPH" in m:
    print("ALREADY DONE")
    raise SystemExit

SWITCH = '''import os

from pipeline import run_pipeline as _classic_pipeline


def run_pipeline(problem, image=None):
    if os.getenv("USE_LANGGRAPH") == "1":
        from graph import run_graph
        return run_graph(problem, image)
    return _classic_pipeline(problem, image)

'''
m = m.replace("from pipeline import run_pipeline\n", SWITCH, 1)
open("main.py", "w", encoding="utf-8").write(m)
print("patched" if "USE_LANGGRAPH" in m else "NO CHANGE")