import json
import os
import re
import time

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    timeout=45,
    max_retries=1,
)
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

LANG_RULE = "Reply in the same language/style as the user's problem (Hinglish stays Hinglish). Keep JSON keys in English."


def ask_json(system: str, user: str) -> dict:
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system + "\n" + LANG_RULE + "\nReturn ONLY valid JSON. No markdown, no commentary."},
            {"role": "user", "content": user},
        ],
    )
    text = resp.choices[0].message.content.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text).strip()
    return json.loads(text)


def stage(name: str, fn, *args):
    t = time.time()
    print(f"[pipeline] {name} ...", flush=True)
    out = fn(*args)
    print(f"[pipeline] {name} done in {time.time() - t:.1f}s", flush=True)
    return out


def analyze(problem: str) -> dict:
    return ask_json(
        "You are the intake agent. Understand the problem. JSON schema: "
        '{"domain": "coding|website_ops|business|study|personal|other", '
        '"summary": "one line", "risk": "low|medium|high", '
        '"missing_info": ["questions that would help, max 3"]}',
        problem,
    )


def find_root_cause(problem: str, analysis: dict) -> dict:
    return ask_json(
        "You are the root cause analysis agent. List 3 likely causes ranked by probability. JSON schema: "
        '{"hypotheses": [{"cause": "...", "evidence": "what supports this", '
        '"probability": 0.0, "how_to_check": "quick check"}]}',
        json.dumps({"problem": problem, "analysis": analysis}),
    )


def generate_solutions(problem: str, analysis: dict, rca: dict) -> dict:
    return ask_json(
        "You are the solution agent. Give 3 distinct solutions. JSON schema: "
        '{"solutions": [{"id": 1, "title": "...", "description": "...", '
        '"pros": ["..."], "cons": ["..."], "effort": "low|medium|high", "risk": "low|medium|high"}]}',
        json.dumps({"problem": problem, "analysis": analysis, "root_causes": rca}),
    )


def decide(problem: str, analysis: dict, rca: dict, sols: dict) -> dict:
    return ask_json(
        "You are the decision agent. Pick the best solution and write the implementation plan. JSON schema: "
        '{"best_solution_id": 1, "reasoning": "why this one", '
        '"steps": ["step 1", "step 2"], '
        '"verification": ["how to confirm the fix worked, measurable"], '
        '"if_it_fails": "fallback plan"}',
        json.dumps({"problem": problem, "analysis": analysis, "root_causes": rca, "solutions": sols}),
    )


def run_pipeline(problem: str) -> dict:
    analysis = stage("1/4 analyze", analyze, problem)
    rca = stage("2/4 root cause", find_root_cause, problem, analysis)
    sols = stage("3/4 solutions", generate_solutions, problem, analysis, rca)
    decision = stage("4/4 decision", decide, problem, analysis, rca, sols)
    return {"analysis": analysis, "root_causes": rca, "solutions": sols, "decision": decision}
