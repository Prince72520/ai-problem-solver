import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
for model in ["gemini-flash-latest", "gemini-2.5-flash", "models/gemini-2.5-flash", "gemini-3.5-flash", "gemini-2.5-flash-lite"]:
    try:
        r = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Say OK"}],
        )
        print("WORKS :", model, "->", r.choices[0].message.content.strip()[:30])
    except Exception as e:
        print("FAILS :", model, "->", str(e)[:80])
