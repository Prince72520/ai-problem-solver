import subprocess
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
