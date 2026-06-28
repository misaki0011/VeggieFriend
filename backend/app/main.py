import json
import os
import random

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.models import (
    ChatRequest,
    ChatResponse,
    FriendshipInfo,
    StateResponse,
    XPRequest,
    XPResponse,
)
from app.skills.friendship_skills import (
    calculate_level_from_xp,
    get_exposure_task,
    get_friendship_name,
    xp_to_next_level,
    can_give_quiz,
)
from app.skills.level_up_scripts import get_level_up_script

app = FastAPI(title="Veggie Friend API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_DEFAULT_STATE = {
    "child": {"name": "Hana", "age": 7},
    "character": {"name": "Maitake", "image": "maitakemushroom.png"},
    "friendship": {"total_xp": 0},
    "conversation": [],
    "vegetables_tried": [],
    "active_script": None,
    "dialogue_pool": {},
}


def _read_state() -> dict:
    if not settings.state_file.exists():
        _write_state(_DEFAULT_STATE)
    state = json.loads(settings.state_file.read_text(encoding="utf-8"))
    state.setdefault("dialogue_pool", {})
    state.setdefault("active_script", None)
    return state


def _write_state(state: dict) -> None:
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.state_file.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _build_friendship_info(total_xp: int) -> FriendshipInfo:
    level = calculate_level_from_xp(total_xp)
    return FriendshipInfo(
        level=level,
        name=get_friendship_name(level),
        total_xp=total_xp,
        xp_to_next=xp_to_next_level(total_xp),
        exposure_task=get_exposure_task(level),
        quiz_enabled=can_give_quiz(level),
    )


def _build_state_response(state: dict) -> StateResponse:
    total_xp = state["friendship"]["total_xp"]
    return StateResponse(
        child_name=state["child"]["name"],
        child_age=state["child"]["age"],
        character_name=state["character"]["name"],
        character_image=state["character"]["image"],
        friendship=_build_friendship_info(total_xp),
        vegetables_tried=state.get("vegetables_tried", []),
    )


async def _generate_and_store_pool(level: int, vegetables_tried: list[str] | None = None) -> None:
    os.environ.setdefault("GOOGLE_API_KEY", settings.google_api_key)
    from app.agent import generate_pool_async
    pool = await generate_pool_async(level, vegetables_tried)
    state = _read_state()
    state["dialogue_pool"][str(level)] = pool
    _write_state(state)


@app.get("/api/state", response_model=StateResponse)
def get_state():
    return _build_state_response(_read_state())


def _serve_script_turn(state: dict, script: dict) -> ChatResponse:
    if script["type"] == "1turn":
        state["active_script"] = None
        _write_state(state)
        return ChatResponse(character_says=script["character_says"], choices=[])

    # 3-turn
    if script.get("turn", 1) == 1:
        script["turn"] = 2
        state["active_script"] = script
        _write_state(state)
        return ChatResponse(
            character_says=script["character_says"],
            choices=script["choices"],
            is_quiz=script.get("is_quiz", False),
            correct_answer=script.get("correct_answer") if script.get("is_quiz") else None,
        )

    # turn == 2: final reply
    state["active_script"] = None
    _write_state(state)
    return ChatResponse(character_says=script["reply"], choices=[])


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest = ChatRequest()):
    state = _read_state()

    active = state.get("active_script")
    if active:
        return _serve_script_turn(state, active)

    total_xp = state["friendship"]["total_xp"]
    level = calculate_level_from_xp(total_xp)

    pool = state.get("dialogue_pool", {}).get(str(level), [])
    if pool:
        script = dict(random.choice(pool))
        script["turn"] = 1
        state["active_script"] = script
        _write_state(state)
        return _serve_script_turn(state, script)

    return ChatResponse(
        character_says="I'm getting ready — tap me again in a moment!",
        choices=[],
    )


@app.post("/api/generate-pool")
def generate_pool_route(background_tasks: BackgroundTasks, level: int | None = None):
    state = _read_state()
    target_level = level if level is not None else calculate_level_from_xp(state["friendship"]["total_xp"])
    background_tasks.add_task(_generate_and_store_pool, target_level, state.get("vegetables_tried", []))
    return {"queued": target_level}


@app.post("/api/generate-pool/current")
def generate_pool_current(background_tasks: BackgroundTasks):
    state = _read_state()
    level = calculate_level_from_xp(state["friendship"]["total_xp"])
    vegetables = state.get("vegetables_tried", [])
    background_tasks.add_task(_generate_and_store_pool, level, vegetables)
    return {"queued": level, "vegetables": vegetables}


@app.post("/api/xp", response_model=XPResponse)
def give_xp(req: XPRequest, background_tasks: BackgroundTasks):
    if req.amount <= 0:
        raise HTTPException(status_code=400, detail="amount must be positive")

    state = _read_state()
    old_xp = state["friendship"]["total_xp"]
    old_level = calculate_level_from_xp(old_xp)

    new_xp = old_xp + req.amount
    new_level = calculate_level_from_xp(new_xp)
    level_up = new_level > old_level

    state["friendship"]["total_xp"] = new_xp
    if req.veggie_name:
        state.setdefault("vegetables_tried", [])
        if req.veggie_name not in state["vegetables_tried"]:
            state["vegetables_tried"].append(req.veggie_name)
    if level_up:
        script = get_level_up_script(new_level)
        state["active_script"] = script
        background_tasks.add_task(_generate_and_store_pool, new_level, state.get("vegetables_tried", []))
    _write_state(state)

    friendship = _build_friendship_info(new_xp)
    return XPResponse(
        child_name=state["child"]["name"],
        child_age=state["child"]["age"],
        character_name=state["character"]["name"],
        character_image=state["character"]["image"],
        friendship=friendship,
        vegetables_tried=state.get("vegetables_tried", []),
        level_up=level_up,
        new_task=get_exposure_task(new_level) if level_up else None,
    )


@app.delete("/api/veggie/{veggie_name}")
def remove_veggie(veggie_name: str):
    state = _read_state()
    state.setdefault("vegetables_tried", [])
    if veggie_name in state["vegetables_tried"]:
        state["vegetables_tried"].remove(veggie_name)
        _write_state(state)
    return {"ok": True}


@app.post("/api/reset")
def reset():
    _write_state(_DEFAULT_STATE)
    return {"ok": True}
