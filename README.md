# VeggieFriend

An AI-powered children's app where a maitake mushroom character (Maitake) helps kids aged 4–10 gradually befriend vegetables. Parents award XP as kids try vegetables; XP advances the friendship level from Stranger to Best Friend.

## Prerequisites

- Python 3.11+
- Node.js 18+
- A [Google AI Studio](https://aistudio.google.com/) API key (Gemini)

## Project Structure

```
VeggieFriend/
├── backend/   # Python, FastAPI + Google ADK + FastMCP
├── frontend/  # Next.js (TypeScript, Tailwind CSS)
└── asset/     # Character art
```

## Backend Setup

```bash
cd backend

# Create virtual environment and install dependencies
python3 -m venv .venv
.venv/bin/pip install -e .

# Configure environment
cp .env.example .env
```

Edit `backend/.env` and add your API key:

```env
GOOGLE_API_KEY=your_api_key_here
DATA_DIR=./data
# Optional: override the model (default: gemini-2.0-flash)
# GEMINI_MODEL=gemini-1.5-flash
```

Start the backend:

```bash
cd backend
.venv/bin/uvicorn app.main:app --reload
# Server runs on http://localhost:8000
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
# App runs on http://localhost:3000
```

## Usage

1. Open **http://localhost:3000** — the kid view
2. Tap Maitake to start a conversation
3. Open **http://localhost:3000/parent** — the parent view
4. Award XP when your child completes a real-world challenge (looking at, touching, or tasting a vegetable)
5. Back in the kid view, tap **Generate new dialogue** (or call `POST /api/generate-pool/current`) to generate fresh AI dialogue for the current level

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/state` | Get current app state (XP, friendship level, etc.) |
| `POST` | `/api/chat` | Get next dialogue script from Maitake |
| `POST` | `/api/xp` | Award XP (body: `{"xp": 10, "veggie_name": "broccoli"}`) |
| `POST` | `/api/generate-pool/current` | Trigger AI pool generation for the current level |

## Architecture

The app uses a **multi-agent** pipeline powered by [Google ADK](https://google.github.io/adk-docs/):

- **Pool Generator** (orchestrator agent) — writes dialogue scripts for the current friendship level
- **Quiz Specialist** (sub-agent) — looks up real vegetable facts via MCP, writes grounded quiz questions
- **MCP Server** (`app/mcp/state_server.py`) — exposes state and vegetable facts as tools

Dialogue pools are generated in the background and stored in `backend/data/state.json`.

## Friendship Levels

| Level | Name | XP | Today's Challenge |
|-------|------|----|-------------------|
| 0 | Stranger | 0 | Look |
| 1 | Curious | 10 | Touch |
| 2 | Acquaintance | 25 | Smell |
| 3 | New Friend | 45 | Tiny Taste |
| 4 | Friend | 70 | One Bite |
| 5 | Good Friend | 100 | Three Bites |
| 6 | Close Friend | 140 | Small Serving |
| 7 | Best Friend | 190 | Full Serving |

Quizzes unlock at level 3 (New Friend).

## Development Commands

```bash
# Backend
cd backend
.venv/bin/uvicorn app.main:app --reload   # dev server
.venv/bin/python app/mcp/state_server.py  # test MCP server standalone

# Frontend
cd frontend
npm run dev        # dev server
npm run build      # production build
npm run lint       # ESLint
npm run typecheck  # TypeScript check
```
