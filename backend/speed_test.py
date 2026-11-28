import os, time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    timeout=40,
    max_retries=0,
)
for model in ["gemini-flash-latest", "gemini-3.5-flash"]:
    t = time.time()
    try:
        r = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Give 3 short tips to speed up a slow website, as JSON."}],
        )
        print("OK   :", model, round(time.time() - t, 1), "sec")
    except Exception as e:
        print("FAIL :", model, round(time.time() - t, 1), "sec ->", str(e)[:150])
