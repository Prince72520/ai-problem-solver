import re
src = open("pipeline.py", encoding="utf-8").read()
NEW = r"""FALLBACK_MODELS = ["gemini-flash-latest", "gemini-3.1-flash-lite", "gemini-3.5-flash-lite"]
RETRY_CODES = ("503", "429", "500", "timed out", "Timeout")


def create_with_retry(**kwargs):
    first = kwargs.pop("model", MODEL)
    models = [first] + [m for m in FALLBACK_MODELS if m != first]
    last = None
    for model in models:
        for wait in (0, 10):
            if wait:
                print(f"[pipeline] {model} busy, {wait}s baad dobara try...", flush=True)
                time.sleep(wait)
            try:
                return client.chat.completions.create(model=model, **kwargs)
            except Exception as e:
                last = e
                if not any(code in str(e) for code in RETRY_CODES):
                    break
        print(f"[pipeline] {model} chala nahi, agla model try kar raha hoon...", flush=True)
    raise last
"""
out = re.sub(r"def create_with_retry\(.*?(?=\ndef ask_json)", lambda m: NEW + "\n", src, count=1, flags=re.S)
open("pipeline.py", "w", encoding="utf-8").write(out)
print("patched" if "FALLBACK_MODELS" in out else "NO CHANGE")
