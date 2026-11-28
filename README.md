# AI Real-Time Problem Solver

![Dashboard 1](docs/dashboard-1.png)

![Dashboard 2](docs/dashboard-2.png)

Ek AI system jo problem (text, voice ya screenshot) lekar root cause dhundhta hai, solutions compare karta hai, plan banata hai, aur fix ke baad **khud measure karke verify** karta hai.

## Kya karta hai

1. Problem samajhta hai aur domain pehchanta hai (coding, website, business, study, personal)
2. Sahi **specialist agent** ko route karta hai
3. Root causes ko probability ke saath rank karta hai
4. 3 solutions banata hai (pros, cons, effort, risk) aur best chunta hai
5. Plan ke har step par **risk tag** (safe / medium / risky) lagata hai, aur risky steps par **user ki approval** maangta hai
6. Fix ke baad **Verify**: website ko dobara measure karke Before vs After dikhata hai
7. Fix fail ho to **agla solution** chunta hai (self-correction), pehle fail hue ko dobara nahi
8. **Confidence score** sabut se nikalta hai, sirf model ke bharose par nahi

## Architecture

```
React dashboard (Vite)
   |  REST
FastAPI backend
   |-- Pipeline: Analyze -> Root Cause -> Solutions -> Decision
   |      (specialist prompt per domain, JSON outputs, retry + fallback models)
   |-- Tools:  website probe | live web search | Docker code sandbox
   |-- /verify (Before vs After)   /next_solution (self-correction)
   |-- Postgres (history)
Gemini API (OpenAI-compatible endpoint)
```

## Tech stack

Python, FastAPI, React (Vite), PostgreSQL, Docker, Gemini API, DuckDuckGo search, browser Web Speech API.

## Safety

- **Code sandbox:** Docker container, no network, 128 MB RAM, 0.5 CPU, 15 s limit, read-only filesystem. User ki checkbox approval ke bina code nahi chalta.
- **Human approval:** risky steps Approve/Reject ke bina aage nahi badhte. Abhi AI koi step khud execute nahi karta.
- **Prompt injection:** web search results ko sirf reference data maana jata hai.
- API key `.env` mein, git mein nahi.

## Evaluation

12 test problems (coding 4, website 3, business 2, study 2, personal 1). Poori table `backend/EVAL_RESULTS.md` mein.

| Metric | Result |
|---|---|
| Pipeline completion | 12/12 |
| Domain routing accuracy | 11/12 (92%) |
| Plan mein verification steps | 12/12 |
| Web sources attached | 7/12 |

**Limitations (honest):**
- Ye pipeline completion aur routing naapta hai, solution ki asli correctness nahi. Asli verification sirf website (probe) aur coding (sandbox) cases mein hoti hai.
- "Expected keyword" check ek rough proxy hai, isliye report nahi kiya.
- Avg time (179 s) free tier ki retry/wait ki wajah se zyada hai.
- Risk tags keyword-based hain, AI classification nahi.
- Specialist agents abhi ek hi model ke alag prompts hain.

## Run karna

Zaroori: Docker Desktop, Python 3.12+, Node 20+, Gemini API key.

```
docker compose up -d

cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # key daalo
uvicorn main:app --reload

cd ../frontend
npm install
npm run dev                 # http://localhost:5173
```

## Aage ka kaam

Live streaming progress, LangGraph migration, real execution tools (approval gate ke peeche), zyada test problems aur asli verification metrics.
