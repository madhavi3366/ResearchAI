# ResearchAI

ResearchAI is a portfolio-quality autonomous research agent that decomposes a user query into sub-questions, gathers sources, analyzes evidence, fact-checks claims, and generates a professional report.

## Stack

- Frontend: React + Vite + Tailwind CSS
- Backend: FastAPI + SQLite
- Agent orchestration: LangGraph
- Search: Tavily API (optional)
- AI: OpenAI API (optional)

## Local development

### Backend

```bash
cd backend
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

### Environment

Create a `.env` file inside `backend` with:

```env
OPENAI_API_KEY=your_key_here
TAVILY_API_KEY=your_key_here
RESEARCHAI_DEMO_MODE=false
```

If the API keys are absent, the app automatically runs in safe demo mode with local heuristics so the workflow remains usable.

## Features

- Multi-agent planning, research, summarization, fact-checking, and report generation
- LangGraph workflow with retry handling and conditional branching
- SQLite persistence for research jobs and metadata
- Markdown export for reports
- Modern UI for submitting a query and viewing report output
