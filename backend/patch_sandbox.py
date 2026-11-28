SANDBOX = '''import subprocess
import uuid

IMAGE = "python:3.12-slim"


def run_python(code: str, timeout: int = 15) -> dict:
    """Run Python code in a locked-down Docker container (no network, limited memory/CPU)."""
    name = "sandbox-" + uuid.uuid4().hex[:8]
    cmd = [
        "docker", "run", "--rm", "-i", "--name", name,
        "--network", "none",
        "--memory", "128m",
        "--cpus", "0.5",
        "--pids-limit", "64",
        "--read-only",
        "--tmpfs", "/tmp:size=16m",
        IMAGE, "python", "-",
    ]
    try:
        p = subprocess.run(
            cmd, input=code, capture_output=True,
            text=True, encoding="utf-8", errors="replace", timeout=timeout,
        )
        return {
            "exit_code": p.returncode,
            "stdout": p.stdout[-3000:],
            "stderr": p.stderr[-3000:],
            "timed_out": False,
        }
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)
        return {"exit_code": None, "stdout": "", "stderr": f"Timeout: code {timeout}s mein khatam nahi hua", "timed_out": True}
    except FileNotFoundError:
        return {"exit_code": None, "stdout": "", "stderr": "Docker nahi mila. Docker Desktop chalu karo.", "timed_out": False}
'''
open("sandbox.py", "w", encoding="utf-8").write(SANDBOX)
print("sandbox.py written")

m = open("main.py", encoding="utf-8").read()
if "run_python" in m:
    print("main.py ALREADY DONE")
else:
    m = m.replace("from tools import probe", "from tools import probe\nfrom sandbox import run_python", 1)
    m += '''

class RunRequest(BaseModel):
    code: str


@app.post("/run")
def run_code(req: RunRequest):
    if len(req.code) > 20000:
        raise HTTPException(status_code=400, detail="Code bahut lamba hai (max 20000 characters)")
    return run_python(req.code)
'''
    open("main.py", "w", encoding="utf-8").write(m)
    print("main.py patched" if "def run_code" in m else "main.py NO CHANGE")