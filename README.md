# AI-First CRM HCP Module — Log Interaction Screen

An AI-first "Log Interaction Screen" for a pharma CRM's Healthcare Professional (HCP) module.
Field reps can log an HCP interaction either through a structured form or a conversational
AI assistant — both paths write to the same underlying data through a LangGraph agent backed
by Groq-hosted LLMs.

## Status

This project is under active development. See the sections below as they fill in:

- [ ] Architecture overview
- [ ] Tech stack
- [ ] LangGraph agent & tools
- [ ] Data model
- [ ] Getting started
- [ ] API reference
- [ ] Seed data
- [ ] Known limitations

## Tech Stack (summary)

- **Frontend**: React + Redux Toolkit + RTK Query, Tailwind CSS, Google Inter
- **Backend**: Python + FastAPI, SQLAlchemy (async) + Alembic
- **AI Agent**: LangGraph, `langchain-groq`
- **LLMs**: Groq — `gemma2-9b-it` (primary), `llama-3.3-70b-versatile` (history summarization)
- **Database**: PostgreSQL
- **Local dev**: Docker Compose (`docker compose up --build`)

Full setup and usage instructions will be added once the backend and frontend are in place.
