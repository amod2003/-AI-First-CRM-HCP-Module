# AI-First CRM HCP Module — Log Interaction Screen

An AI-first "Log Interaction Screen" for a pharma CRM's Healthcare Professional (HCP) module.
Field reps can log an HCP interaction either through a **structured form** or a **conversational
AI assistant** — both paths write through the same backend service, so the data is identical no
matter which one is used. The AI assistant is a **LangGraph** agent with 6 tools, backed by
**Groq**-hosted LLMs.

## Overview

The reference screen has two panes:

- **Left — structured form**: HCP search/select, interaction type, date/time, attendees, topics
  discussed (with a consent-gated "Summarize from Voice Note" flow), materials shared / samples
  distributed (search-add), observed sentiment, outcomes, follow-up actions, and an AI Suggested
  Follow-ups list.
- **Right — AI assistant**: a chat box where a rep can type something like *"Met Dr. Smith,
  discussed Product X efficacy, positive sentiment, shared brochure"* and the agent extracts the
  structured fields, resolves the HCP/materials, and logs the interaction — the same record the
  form would have produced.

When the assistant logs or edits an interaction, the form on the left **automatically populates**
with what was just said in chat, including the AI-suggested follow-ups — a visible demonstration
that both paths converge on one data model.

## Architecture

```
React (Redux Toolkit + RTK Query)
        │                    │
        │ REST (form path)   │ POST /chat/agent (chat path)
        ▼                    ▼
                FastAPI
        │                    │
        ▼                    ▼
interaction_service    LangGraph agent ──tools──▶ interaction_service (same functions)
        │                                              │
        └──────────────────► PostgreSQL ◄──────────────┘
                                   ▲
                          Groq (gemma2-9b-it successor + llama-3.3-70b-versatile)
```

The structured form's `POST /interactions` / `PATCH /interactions/{id}` call
`interaction_service` directly — fast and deterministic, no LLM in that path. The chat endpoint
(`POST /chat/agent`) is the **only** place the LangGraph agent is invoked; its `log_interaction`
and `edit_interaction` tools call those *same* `interaction_service` functions internally. One
source of truth for persistence, regardless of entry method.

## Tech Stack

| Layer | Choice |
|---|---|
| Frontend | React 18 + Vite + TypeScript, Redux Toolkit + RTK Query, Tailwind CSS, Google Inter |
| Backend | Python 3.11, FastAPI, SQLAlchemy 2.0 (async) + Alembic |
| AI Agent Framework | **LangGraph** (`langgraph`, `langchain-core`), `langchain-groq` |
| LLMs | Groq — see [note on models](#note-on-the-groq-model) below |
| Database | PostgreSQL 16 |
| Local dev | Docker Compose (`db`, `backend`, `frontend`) |

### Note on the Groq model

The assignment specifies `gemma2-9b-it`. **Groq has since decommissioned that model** — a live
call against it returns `model_decommissioned`. The primary model now defaults to
**`llama-3.1-8b-instant`**, the closest currently-supported equivalent (small, fast,
tool-calling capable — same role `gemma2-9b-it` would have played). `llama-3.3-70b-versatile`
is still supported and is used as specified for the history-summarization tool. Override either
via `GROQ_PRIMARY_MODEL` / `GROQ_SUMMARY_MODEL` in `.env` if Groq reinstates `gemma2-9b-it` or
you'd like to try a different model.

## LangGraph Agent

**Role**: a conversational assistant sitting behind the chat panel. It interprets the rep's free
text, decides — via the LLM's native tool-calling, not hand-rolled intent classification — which
of 6 tools to call (if any), executes it, and replies in one or two sentences summarizing the
result.

**Graph** (`backend/app/agent/graph.py`): a standard ReAct-style tool-calling loop.

```
START ──▶ agent ──(no tool_calls)──▶ END
            ▲  │
            │  └──(tool_calls present)──▶ tools ──┘
            └───────────────────────────────────────┘
```

The `agent` node calls the primary Groq model bound to all 6 tools; the `tools` node is
LangGraph's prebuilt `ToolNode`. State is a single `messages` ledger (LangGraph's
`add_messages` reducer) — the standard, minimal `AgentState` shape.

### Tools (6 — 5 required, +1 margin)

1. **`log_interaction`** *(mandatory)* — the LLM extracts structured fields (HCP, type,
   date/time, topics, materials/samples mentioned, sentiment, outcomes) directly as tool-call
   arguments (this **is** the entity extraction). The tool then fuzzy-matches the HCP and
   material names against the database, generates 2-3 AI-suggested follow-ups via a short Groq
   prompt, and persists via `interaction_service`.
2. **`edit_interaction`** *(mandatory)* — resolves the target interaction either by id or by
   "most recent interaction with `<HCP>`" (e.g. *"change the sentiment on my last visit to Dr.
   Smith to positive"*), applies the field updates, and returns a before/after diff.
3. **`search_hcp_profile`** — HCP record plus interaction-history stats (count, last
   date/sentiment, materials shared).
4. **`search_materials`** — searches the materials/samples catalog, optionally filtered by type.
5. **`suggest_next_best_action`** — 1-3 ranked follow-up suggestions from HCP tier, last
   interaction sentiment, open follow-ups, and days since last contact.
6. **`summarize_hcp_history`** — a QBR-style narrative summary of engagement with an HCP, using
   **`llama-3.3-70b-versatile`** rather than the primary model, since this is a longer-context
   narrative-synthesis task rather than fast entity extraction.

All 6 tools were verified live against a real Postgres database and a real Groq API key,
end-to-end through natural conversation (including multi-turn context like "my last visit to Dr.
Sharma"). Two real issues surfaced by that testing and fixed:

- Groq validates tool-call arguments strictly against the JSON schema *before* the tool runs.
  The smaller model occasionally emitted a plain string instead of an array for list-typed args
  (`materials_mentioned`, `attendees`); the schema now accepts `list[str] | str` with a
  before-validator that normalizes, so Groq's own validation doesn't reject the call.
- The model initially answered a materials question from a guess instead of calling
  `search_materials`, hallucinating a nonexistent product variant. The system prompt now
  explicitly forbids answering CRM questions from memory — always call the matching tool first.

## Data Model

PostgreSQL, UUID primary keys, all tables timestamped.

- **`reps`** — id, name, email
- **`hcps`** — id, name, specialty, institution, email, phone, tier (A/B/C)
- **`materials`** — id, name, type (`material`/`sample`), category, description
- **`interactions`** — id, hcp_id, rep_id, interaction_type, date, time, attendees[],
  topics_discussed, sentiment, outcomes, follow_up_actions, ai_suggested_follow_ups (JSON),
  **source** (`form`/`chat` — which UI path created it), raw_chat_text
- **`interaction_materials`** — join table (interaction_id, material_id, quantity)
- **`chat_messages`** — session_id, role (user/assistant/tool), content, tool_name, tool_output —
  chat history + a visible audit trail of every tool call

## Getting Started

**Prerequisites**: Docker + Docker Compose, and a [Groq API key](https://console.groq.com/keys).

```bash
cp .env.example .env
# edit .env and set GROQ_API_KEY to your own key

docker compose up --build
```

That single command runs the Postgres migration, seeds demo data (idempotent — safe to restart),
and starts both servers:

- Frontend: http://localhost:5173
- Backend API docs: http://localhost:8000/docs

To wipe and reseed demo data (e.g. before recording a demo video):

```bash
docker compose exec backend python -m app.seed.run_seed --reset
```

## API Reference

All endpoints under `/api/v1`.

| Method | Path | Description |
|---|---|---|
| GET | `/hcps?search=` | Search/list HCPs |
| GET | `/hcps/{id}` | HCP detail |
| GET | `/hcps/{id}/interactions` | HCP's interaction history |
| GET | `/materials?search=&type=` | Search materials/samples catalog |
| POST | `/interactions` | Create an interaction (structured form path) |
| GET | `/interactions/{id}` | Interaction detail |
| GET | `/interactions?hcp_id=&rep_id=` | List/filter interactions |
| PATCH | `/interactions/{id}` | Update an interaction |
| POST | `/chat/agent` | Send a chat message to the LangGraph agent |
| GET | `/chat/{session_id}/history` | Reload a chat session's history |

## Seed Data

1 rep ("Alex Rivera" — the fixed demo user, no auth in this scope), 6 HCPs across specialties
(Oncology ×3, Cardiology, Endocrinology, Neurology) with varied tiers, 10 materials/samples
across product lines, and 9 backdated interactions with a mix of type/sentiment/source — enough
real history for `search_hcp_profile`, `suggest_next_best_action`, and `summarize_hcp_history`
to have real material to demo against.

## Running Locally Without Docker

```bash
# backend
cd backend
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql+asyncpg://<user>:<pass>@localhost:5432/<db>
export GROQ_API_KEY=your_key
alembic upgrade head
python -m app.seed.run_seed
uvicorn app.main:app --reload

# frontend (separate terminal)
cd frontend
npm install
npm run dev
```

## Known Limitations

- **No authentication** — single fixed demo rep, out of scope for this take-home.
- **Voice note capture is mocked** — the "Summarize from Voice Note" button implements the
  real consent-gated UI flow, but takes a pasted transcript rather than actually recording/
  transcribing audio (documented in `TopicsDiscussedField.tsx`).
- **Re-submitting a chat-synced form creates a new interaction** rather than updating the one
  chat just created — the form's submit path is intentionally the fast, deterministic "create"
  path; editing an existing interaction goes through the chat's `edit_interaction` tool.
- **No automated test suite** — out of scope for the assignment; correctness was instead
  verified by exercising every layer live against a real Postgres database, a real Groq API key,
  and a real (headless) browser, as documented in the commit history.

## Demo Video

_Link to be added after recording._
