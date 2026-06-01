# Job Trend Analyzer

> **Real-time job market intelligence platform** — tracks skill demand, salary trends, and hiring patterns across the global tech market. Built as a production-quality SaaS portfolio project.

![TypeScript](https://img.shields.io/badge/TypeScript-5.4-3178C6?style=flat-square&logo=typescript)
![React](https://img.shields.io/badge/React-18.3-61DAFB?style=flat-square&logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat-square&logo=fastapi)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?style=flat-square&logo=postgresql)

---

## What It Does

The platform answers key job-market questions using live data collected from multiple free job APIs:

| Question | Where to look |
|---|---|
| Which skills are most in demand? | Skills → Demand Analytics |
| Which technologies are growing fastest? | Trends → Skill Growth |
| What are the highest-paying skills? | Salary → By Skill |
| Which companies are hiring most? | Companies → Insights |
| Where are jobs located? | Geographic → Country Analysis |
| What should I learn next? | AI Career Advisor |
| What will demand look like next quarter? | Forecast → Skill Forecast |

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│  React + Vite + TypeScript  (Vercel)                         │
│  Tailwind CSS · shadcn/ui · Recharts · Framer Motion         │
│  TanStack Query · Zustand · React Router                     │
└───────────────────────┬──────────────────────────────────────┘
                        │ REST / JSON
┌───────────────────────▼──────────────────────────────────────┐
│  FastAPI (Railway / Render)                                  │
│  ├── /api/v1/dashboard   ├── /api/v1/skills                  │
│  ├── /api/v1/jobs        ├── /api/v1/salary                  │
│  ├── /api/v1/trends      ├── /api/v1/forecast                │
│  ├── /api/v1/companies   ├── /api/v1/geographic              │
│  ├── /api/v1/advisor     └── /api/v1/collector               │
│                                                              │
│  AI Agents: Collector · Skill Analyzer · Salary Analyst      │
│             Forecaster · Career Advisor · Report Generator   │
└───────────────────────┬──────────────────────────────────────┘
                        │ SQLAlchemy async ORM
┌───────────────────────▼──────────────────────────────────────┐
│  PostgreSQL (production) · SQLite (dev / free tier)          │
│  Tables: jobs · skills · job_skills · companies              │
│          trend_snapshots · reports                           │
└──────────────────────────────────────────────────────────────┘
```

---

## Tech Stack

### Frontend
| Layer | Technology |
|---|---|
| Framework | React 18 + Vite + TypeScript |
| Styling | Tailwind CSS + shadcn/ui |
| Charts | Recharts |
| Animations | Framer Motion |
| State | Zustand (client) + TanStack Query (server) |
| Routing | React Router v6 |
| Forms | React Hook Form |
| Icons | Lucide React |

### Backend
| Layer | Technology |
|---|---|
| Framework | FastAPI + Python 3.12 |
| ORM | SQLAlchemy 2.0 (async) |
| Validation | Pydantic v2 |
| Database | PostgreSQL (prod) · SQLite (dev) |
| Migrations | Alembic |
| Scheduler | APScheduler |
| NLP | spaCy + Regex |
| Forecasting | Prophet · scikit-learn (fallback) |
| LLM | Groq SDK (`llama-3.3-70b-versatile`) |
| HTTP Client | httpx (async) |

### Data Sources (all free)
| Source | Coverage | Auth |
|---|---|---|
| RemoteOK API | Remote tech jobs | None required |
| Adzuna API | US, UK, CA, AU, DE, IN | Free key (250 calls/mo) |
| JSearch (RapidAPI) | LinkedIn, Indeed, Glassdoor | Free key (200 calls/mo) |

---

## Project Structure

```
job-trend-analyzer/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/   # FastAPI route handlers
│   │   │   ├── dashboard.py
│   │   │   ├── jobs.py
│   │   │   ├── skills.py
│   │   │   ├── salary.py
│   │   │   ├── trends.py
│   │   │   ├── forecast.py
│   │   │   ├── advisor.py
│   │   │   ├── companies.py
│   │   │   ├── geographic.py
│   │   │   ├── reports.py
│   │   │   └── collector.py
│   │   ├── core/               # Config, logging
│   │   ├── db/                 # Database engine, session
│   │   ├── models/             # SQLAlchemy ORM models
│   │   ├── schemas/            # Pydantic request/response schemas
│   │   ├── services/
│   │   │   ├── agents/         # AI agents (collector, advisor, forecast…)
│   │   │   ├── skill_extractor.py
│   │   │   └── scheduler.py
│   │   └── main.py
│   ├── alembic/                # DB migrations
│   ├── tests/                  # pytest test suite
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── layout/         # AppLayout, Sidebar, TopBar
│   │   │   └── shared/         # StatCard, PageHeader, EmptyState, SkillBadge
│   │   ├── pages/              # One file per route
│   │   ├── stores/             # Zustand global state
│   │   ├── lib/                # API client, utilities
│   │   └── types/              # TypeScript API types
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.ts
│   └── Dockerfile
│
├── docker-compose.yml          # Full local dev stack
├── .github/workflows/ci.yml   # GitHub Actions CI/CD
└── README.md
```

---

## Quick Start

### Prerequisites
- Node.js 20+
- Python 3.12+
- Docker + Docker Compose (optional but recommended)

### Option A — Docker Compose (easiest)

```bash
git clone https://github.com/YOUR_USERNAME/job-trend-analyzer.git
cd job-trend-analyzer

# Copy env files
cp backend/.env.example backend/.env
# Edit backend/.env to add your API keys

docker compose up --build
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- Swagger docs: http://localhost:8000/docs

### Option B — Manual setup

**Backend:**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
cp .env.example .env           # Edit with your API keys
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
echo "VITE_API_URL=http://localhost:8000" > .env.local
npm run dev
```

---

## API Keys Setup

All API keys are **free**. No credit card required.

| Service | Register | Env Variable |
|---|---|---|
| Adzuna | [developer.adzuna.com](https://developer.adzuna.com/) | `ADZUNA_APP_ID` + `ADZUNA_API_KEY` |
| JSearch | [rapidapi.com](https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch) | `JSEARCH_API_KEY` |
| RemoteOK | No key needed | — |
| Groq (AI Advisor) | [console.groq.com/keys](https://console.groq.com/keys) | `GROQ_API_KEY` |

Add them to `backend/.env`:
```env
ADZUNA_APP_ID=your_id_here
ADZUNA_API_KEY=your_key_here
JSEARCH_API_KEY=your_rapidapi_key_here
GROQ_API_KEY=your_groq_key_here
GROQ_MODEL=llama-3.3-70b-versatile   # optional, this is the default
```

---

## Collecting Data

After starting the app, trigger your first data collection:

```bash
# Via the dashboard TopBar → "Collect" button
# Or via the API directly:
curl -X POST http://localhost:8000/api/v1/collector/run
```

The scheduler also runs automatically every day at 2:00 AM.

---

## Running Tests

```bash
cd backend
pip install pytest pytest-asyncio httpx
pytest tests/ -v --asyncio-mode=auto
```

---

## Deployment

### Frontend → Vercel (free)
```bash
cd frontend
npm run build
# Push to GitHub and connect repo in Vercel dashboard
# Set: VITE_API_URL = https://your-backend.railway.app
```

### Backend → Railway (free tier)
```bash
# Connect GitHub repo in Railway dashboard
# Set environment variables from .env.example
# Railway auto-detects Dockerfile and deploys
```

### Database → Railway PostgreSQL (free tier)
```bash
# Add PostgreSQL plugin in Railway dashboard
# Copy DATABASE_URL to backend env vars
# Run: railway run alembic upgrade head
```

---

## API Documentation

Interactive Swagger docs are available at `/docs` when the backend is running:

```
http://localhost:8000/docs
```

Key endpoints:

```
GET  /api/v1/dashboard              — Aggregated KPIs
GET  /api/v1/jobs                   — Paginated, filterable job list
GET  /api/v1/skills/top             — Top skills by demand
GET  /api/v1/salary/by-skill        — Salary per skill
GET  /api/v1/trends/compare         — Multi-skill trend comparison
GET  /api/v1/forecast/skill/{name}  — Demand forecast
POST /api/v1/advisor/advice         — AI career advice
POST /api/v1/collector/run          — Trigger data collection
```

---

## Git Commit Convention

```
feat:     new feature
fix:      bug fix
refactor: code improvement (no behavior change)
test:     add/update tests
docs:     documentation only
ci:       CI/CD changes
chore:    dependency updates, config
```

Suggested commit sequence:
```bash
git commit -m "feat: initial project scaffold and database schema"
git commit -m "feat: add RemoteOK, Adzuna, JSearch collectors"
git commit -m "feat: implement NLP skill extractor"
git commit -m "feat: build FastAPI REST endpoints"
git commit -m "feat: React frontend with Sidebar + Dashboard"
git commit -m "feat: AI Career Advisor page"
git commit -m "feat: trend forecasting with Prophet fallback"
git commit -m "ci: add GitHub Actions CI/CD pipeline"
git commit -m "docs: add comprehensive README"
```

---

## Portfolio Highlights

What makes this project stand out to recruiters:

- **Production architecture** — proper separation of concerns, async throughout, no hacks
- **Full-stack ownership** — built both FastAPI backend and React frontend from scratch
- **Real AI/ML** — NLP skill extraction (spaCy + regex), time-series forecasting (Prophet), AI career advisor
- **Modern SaaS UI** — dark-mode-first, glassmorphism, Framer Motion animations, skeleton loaders
- **Data engineering** — ETL pipeline aggregating 3 live job APIs, deduplication, normalization
- **Best practices** — Pydantic validation, SQLAlchemy ORM, Alembic migrations, pytest suite, GitHub Actions CI/CD

---

## License

MIT — free to use for personal portfolio and learning purposes.

---

*Built as a portfolio project to demonstrate full-stack data engineering and AI/ML skills.*
#   j o b - t r e n d - a n a l y z e r  
 