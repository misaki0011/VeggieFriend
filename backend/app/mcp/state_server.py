import json
import os
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from app.mcp.veggie_facts import VEGGIE_FACTS

mcp = FastMCP("veggie-friend-state")

_DATA_DIR = Path(os.getenv("DATA_DIR", "./data"))
_STATE_FILE = _DATA_DIR / "state.json"
_MAX_HISTORY = 8


def _read() -> dict:
    return json.loads(_STATE_FILE.read_text(encoding="utf-8"))


def _write(state: dict) -> None:
    _STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


@mcp.tool()
def read_state() -> str:
    """Return the current app state as a JSON string."""
    return _STATE_FILE.read_text(encoding="utf-8")


@mcp.tool()
def write_state(state_json: str) -> str:
    """Overwrite the app state file with the provided JSON string."""
    state = json.loads(state_json)
    _write(state)
    return "ok"


@mcp.tool()
def append_conversation(role: str, content: str) -> str:
    """Append a turn to conversation history (role: 'character' or 'child'), trimming to the last 8 turns."""
    state = _read()
    state.setdefault("conversation", [])
    state["conversation"].append({"role": role, "content": content})
    state["conversation"] = state["conversation"][-_MAX_HISTORY:]
    _write(state)
    return "ok"


@mcp.tool()
def get_veggie_fact(name: str) -> str:
    """Return structured facts about a vegetable (color, taste, fun_fact, nutrition, family).
    Use this before writing quiz questions to ensure accuracy."""
    facts = VEGGIE_FACTS.get(name.lower().strip())
    if not facts:
        return json.dumps({"error": f"No facts found for '{name}'. Use general knowledge carefully."})
    return json.dumps({"name": name, **facts})


if __name__ == "__main__":
    mcp.run()
