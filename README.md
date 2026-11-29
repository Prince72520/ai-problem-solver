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
9. **Live progress**: har stage ka status aur result turant screen par aata hai

## Architecture

```
React dashboard (Vite)
   |  REST + SSE (live streaming)
FastAPI backend
   |-- Pipeline: Analyze -> Root Cause -> Solutions -> Decision
   |      (specialist prompt per domain, JSON outputs, retry + fallback models)
   |-- Tools:  website probe | live web search | Docker code sandbox
   |-- /verify (Before vs After)   /next_solution (self-correction)
   |-- Postgres (history)
Gemini API (OpenAI-compatible endpoint)
```

## Tech stack

Python, FastAPI, React (Vite), PostgreSQL, Docker / Docker Compose, Gemini API, DuckDuckGo search, browser Web Speech API.

## Quick start (Docker Compose)

Sirf Docker Desktop chahiye.

```
copy backend\.env.example backend\.env     # .env mein apni Gemini key daalo
docker compose up --build
```

Phir http://localhost:5173 kholo. Backend http://localhost:8000 par chalta hai.

Note: code sandbox ke liye backend container ko host ka Docker socket mount kiya gaya hai. Ye development ke liye theek hai, production mein isse alag sandbox service ke peeche rakhna chahiye.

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
- Sandbox mein internet band hai, isliye `pip install` jaise environment fixes verify nahi ho sakte.

## Manual run (bina Compose ke)

Zaroori: Docker Desktop, Python 3.12+, Node 20+, Gemini API key.

```
docker compose up -d db redis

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

LangGraph migration (real multi-agent), real execution tools (approval gate ke peeche), business/study problems ke liye verification, aur zyada test problems.
## Workflow

LangGraph se bana hai: har stage ek node, aur domain ke hisaab se conditional routing. Diagram: [docs/graph.md](docs/graph.md). Switch: environment variable USE_LANGGRAPH=1 (nahi to purana pipeline chalta hai).

