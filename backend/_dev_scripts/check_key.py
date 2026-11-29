import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
c = OpenAI(api_key=os.getenv("GEMINI_API_KEY"), base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
try:
    n = len(list(c.models.list()))
    print("KEY OK, models:", n)
except Exception as e:
    print("KEY FAIL:", str(e)[:120])
