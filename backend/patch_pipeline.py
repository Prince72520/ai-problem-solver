import re
src = open("pipeline.py", encoding="utf-8").read()
NEW = r'''def ask_json(system: str, user: str) -> dict:
    last = None
    for attempt in range(2):
        resp = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system + "\n" + LANG_RULE + "\nReturn ONLY valid JSON. No markdown, no commentary."},
                {"role": "user", "content": user},
            ],
        )
        text = (resp.choices[0].message.content or "").strip()
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text).strip()
        m = re.search(r"\{.*\}", text, re.S)
        try:
            return json.loads(m.group(0) if m else text)
        except Exception as e:
            last = e
            print(f"[pipeline] JSON parse failed (attempt {attempt + 1}): {e} | raw: {text[:200]!r}", flush=True)
    raise ValueError(f"Model did not return valid JSON: {last}")'''
out = re.sub(r"def ask_json\(.*?\n\n\ndef stage", lambda m: NEW + "\n\n\ndef stage", src, flags=re.S)
open("pipeline.py", "w", encoding="utf-8").write(out)
print("patched" if out != src else "NO CHANGE")
