# SYNTHORA

**Autonomous Evidence Intelligence Engine**  
*Collective Intelligence. Verified Outcomes.*

SYNTHORA is an LLM engineering project exploring evidence-grounded research, multi-agent orchestration, claim verification and transparent evaluation.

## Current status

This starter includes:
- A responsive React + Vite interface.
- Animated research workspace and agent activity preview.
- Evidence Explorer and Evaluation Lab interface shells.
- A FastAPI backend health-check scaffold.

**Important:** Agent activity and the sample research result are currently simulated UI preview data. No live LLM, web search, RAG, or claim verification is connected yet. Those are the next implementation milestones.

## Run frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Run backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open http://127.0.0.1:8000/docs

## Free-first deployment target

- Frontend: Vercel Hobby (subject to plan terms)
- Backend: Render Free (subject to sleeping and resource limits)
- PostgreSQL: Neon Free
- Vector database: Qdrant Cloud free option, subject to availability and limits
- LLM: provider free tier, subject to model-specific quotas

Check each provider's current terms and usage limits before deployment. Never commit API keys. Use environment variables and `.env` files excluded from Git.
