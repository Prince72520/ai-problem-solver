import time

import requests


def probe(url: str, runs: int = 3, timeout: int = 15) -> dict:
    """Measure a website: status, response time, size. Read-only and safe."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    times = []
    status = None
    size = 0
    error = None
    headers = {"User-Agent": "AI-Problem-Solver-Probe/1.0"}

    for _ in range(runs):
        start = time.time()
        try:
            resp = requests.get(url, headers=headers, timeout=timeout)
            status = resp.status_code
            size = len(resp.content)
            times.append(round(time.time() - start, 2))
        except Exception as e:
            error = f"{type(e).__name__}: {str(e)[:150]}"
            break

    result = {"url": url, "status": status, "runs": len(times), "error": error}
    if times:
        result["avg_seconds"] = round(sum(times) / len(times), 2)
        result["max_seconds"] = max(times)
        result["size_kb"] = round(size / 1024, 1)
    return result


def web_search(query: str, n: int = 4) -> list:
    """Live web search (DuckDuckGo). Returns [] if anything fails."""
    try:
        from ddgs import DDGS
        with DDGS() as d:
            res = list(d.text(query, max_results=n))
    except Exception as e:
        print(f"[search] failed: {type(e).__name__}: {str(e)[:120]}", flush=True)
        return []
    return [
        {"title": r.get("title", ""), "url": r.get("href", ""), "snippet": (r.get("body") or "")[:300]}
        for r in res
    ]
