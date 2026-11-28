src = open("pipeline.py", encoding="utf-8").read()
OLD = "        resp = client.chat.completions.create(\n            model=MODEL,\n            messages=[\n                {\"role\": \"system\", \"content\": system"
NEW = "        resp = create_with_retry(\n            model=MODEL,\n            messages=[\n                {\"role\": \"system\", \"content\": system"
src = src.replace(OLD, NEW, 1)
HELPER = '''

def create_with_retry(**kwargs):
    last = None
    for wait in (0, 5, 15, 30):
        if wait:
            print(f"[pipeline] Gemini busy, {wait}s baad dobara try...", flush=True)
            time.sleep(wait)
        try:
            return client.chat.completions.create(**kwargs)
        except Exception as e:
            last = e
            msg = str(e)
            if not any(code in msg for code in ("503", "429", "500", "timed out", "Timeout")):
                raise
    raise last

'''
src = src.replace("\ndef ask_json", HELPER + "\ndef ask_json", 1)
open("pipeline.py", "w", encoding="utf-8").write(src)
print("patched" if "create_with_retry(" in src and "def create_with_retry" in src else "NO CHANGE")
