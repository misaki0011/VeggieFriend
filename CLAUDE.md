# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

VeggieFriend — an AI-powered children's app where a maitake mushroom character (Maitake) talks to kids via NPC-style dialogue and multiple-choice cards. Parents award XP as kids try vegetables; XP advances the friendship level (Stranger → Best Friend). See `spec_draft.md` for the full spec.

## Structure

- `/backend` — Python 3.12, FastAPI + Google ADK + FastMCP
- `/frontend` — Next.js (TypeScript, Tailwind CSS)
- `/asset` — character art (`maitakemushroom.png`)

## Environment

- Python package manager: `uv` (or `python3 -m venv` + pip if uv is unavailable)
- JS package manager: `npm`

```bash
# Backend
cd backend && python3 -m venv .venv && .venv/bin/pip install -e .
cp .env.example .env   # then add your GOOGLE_API_KEY

# Frontend
cd frontend && npm install
```

## Commands

### Backend

```bash
cd backend
.venv/bin/uvicorn app.main:app --reload       # dev server on :8000
.venv/bin/python app/mcp/state_server.py      # test MCP server standalone
```

### Frontend

```bash
cd frontend
npm run dev        # dev server on :3000
npm run build      # production build
npm run lint       # ESLint
npm run typecheck  # tsc --noEmit
```

## Architecture

### Friendship system

Eight levels (Stranger → Best Friend) computed at runtime from `total_xp` in `backend/data/state.json`. Thresholds and names live in `backend/app/skills/friendship_skills.py`. Quizzes unlock at level 3 (New Friend).

### Backend request flow

```
POST /api/chat
  → app/main.py
  → app/agent.py       (ADK agent, calls Gemini 2.0 Flash)
      tools: friendship_skills + dialogue_skills (as ADK tools)
             + MCP tools from app/mcp/state_server.py (via stdio)
  → returns {character_says, choices, is_quiz?, correct_answer?}
  → main.py appends to conversation history in state.json
```

### State

Single-family, no auth. All state lives in `backend/data/state.json` (child info, XP, conversation history, vegetables tried). The MCP server (`app/mcp/state_server.py`) exposes `read_state`, `write_state`, and `append_conversation` tools so the ADK agent can access it.

### Skills pattern

`backend/app/skills/` contains pure Python functions with no side effects. They are registered as ADK tools in `agent.py` and also called directly in `main.py` for non-agent routes (`/api/state`, `/api/xp`).

### Frontend pages

- `/` — Kid view: Maitake character + dialogue bubble + choice cards + friendship bar
- `/parent` — Parent view: current friendship level + XP award buttons

API calls centralized in `frontend/src/lib/api.ts`.
