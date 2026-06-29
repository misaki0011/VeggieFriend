import json
import logging
import os
import sys

logger = logging.getLogger(__name__)

from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools.agent_tool import AgentTool
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset, StdioConnectionParams
from google.genai import types

from app.config import settings
from app.skills.dialogue_skills import get_greeting, get_quiz_question
from app.skills.friendship_skills import get_exposure_task, get_friendship_name, can_give_quiz

# ---------------------------------------------------------------------------
# Quiz specialist agent instructions
# ---------------------------------------------------------------------------

_QUIZ_INSTRUCTION = """\
You are a quiz question specialist for Maitake, a children's vegetable app character.
Your only job: given a vegetable name and friendship level, produce ONE quiz question.

Steps (always follow in order):
1. Call get_veggie_fact(name) with the vegetable name you received.
2. Based ONLY on the returned facts, write one multiple-choice quiz question suitable for age 4–10.
3. Return ONLY a JSON object — no other text:
{
  "character_says": "question text here?",
  "choices": ["Option A", "Option B", "Option C"],
  "correct_answer": "Option A",
  "reply": "Short encouraging reply (1–2 sentences)."
}

Rules:
- Never guess or hallucinate facts. Always call get_veggie_fact first.
- Choices: max 5 words each, 2–3 options.
- correct_answer must match one of the choices exactly.
"""

# ---------------------------------------------------------------------------
# Pool generator (orchestrator) instructions
# ---------------------------------------------------------------------------

_POOL_INSTRUCTION = """\
You are a content writer for Maitake, a warm maitake mushroom character in a children's app.
Generate NPC conversation scripts for the given friendship level.

Script rules:
- Language must be simple and fun (age 4–10). Short sentences.
- "1turn": Maitake says one thing, no child reply needed.
- "3turn": Maitake says + child picks a card + Maitake replies. Reply is the same regardless of card chosen.
- "quiz" (3turn with is_quiz:true): A quiz entry produced by quiz_specialist — copy it in as-is.
- Choices: max 5 words each, 2–3 options.
- Replies: 1–2 encouraging sentences.

Tools and when to use them:
- get_greeting(level): Call this for the opening 1turn script. Use the returned text as-is.
- get_quiz_question(level): Call this when no vegetables have been tried yet.
  Use the returned question, choices, and correct_answer exactly.
- quiz_specialist: Call this when specific vegetables have been tried.
  Pass a message like "vegetable: broccoli" and it will return a complete quiz JSON object.
  Copy that object into the array with is_quiz:true added.

Quiz strategy:
- If vegetables_tried is empty → call get_quiz_question(level)
- If vegetables_tried is not empty → call quiz_specialist with one of those vegetable names

Return ONLY a JSON array, no other text:
[
  {"type":"1turn","character_says":"..."},
  {"type":"3turn","character_says":"...","choices":["A","B"],"reply":"..."},
  {"type":"3turn","character_says":"Quiz question?","choices":["A","B","C"],"is_quiz":true,"correct_answer":"A","reply":"..."}
]
"""


_TONE_BY_LEVEL = {
    0: "You are a complete stranger to this child. Be shy and formal — very short, careful sentences. Introduce yourself cautiously as if nervous.",
    1: "You just recognized the child again. Still shy, but show a tiny bit of curiosity. Keep it brief and gentle.",
    2: "You are an acquaintance. Speak in a friendly but still somewhat reserved way — a little warmer each time.",
    3: "You are a new friend! Feel excited to connect. Be a little playful and enthusiastic.",
    4: "You are friends. Speak comfortably and warmly. Celebrate their bravery with vegetables!",
    5: "You are good friends. Be very warm and encouraging. Cheer their progress enthusiastically!",
    6: "You are close friends. Be deeply caring and personal — reference how far you've grown together.",
    7: "You are BEST FRIENDS! Be the most enthusiastic, celebratory, and joyful possible.",
}


def _build_prompt(
    level: int,
    level_name: str,
    exposure_task: str,
    quiz_enabled: bool,
    vegetables_tried: list[str],
) -> str:
    tone_note = _TONE_BY_LEVEL.get(level, _TONE_BY_LEVEL[7])
    quiz_note = (
        "Include exactly 1 quiz conversation (type 3turn, is_quiz:true). "
        "Call quiz_specialist (if vegetables tried) or get_quiz_question (if none tried)."
        if quiz_enabled
        else "Do NOT include any quiz conversations."
    )
    if vegetables_tried:
        veggie_context = (
            f"Vegetables this child has already tried: {', '.join(vegetables_tried)}.\n"
            "Reference these vegetables naturally in your dialogue. "
            "For the quiz, call quiz_specialist with one of these vegetable names."
        )
    else:
        veggie_context = "No specific vegetables tried yet — use general vegetable themes."
    return (
        f"Friendship level: {level} ({level_name})\n"
        f"Current exposure task for the child: {exposure_task}\n"
        f"Quiz enabled: {quiz_enabled}\n"
        f"Maitake's personality at this level: {tone_note}\n\n"
        f"{veggie_context}\n\n"
        f"Generate exactly 6 conversation scripts:\n"
        f"- 3 × type '1turn'\n"
        f"- 2 × type '3turn' (non-quiz)\n"
        f"- {quiz_note}\n\n"
        "Be warm, gentle, and encouraging. Return ONLY the JSON array."
    )


def _make_mcp_toolset() -> McpToolset:
    mcp_server_path = str(os.path.dirname(__file__) + "/mcp/state_server.py")
    return McpToolset(
        connection_params=StdioConnectionParams(
            server_params={
                "command": sys.executable,
                "args": [mcp_server_path],
                "env": {**os.environ},
            }
        )
    )


async def _run_pool_agent(
    level: int,
    level_name: str,
    exposure_task: str,
    quiz_enabled: bool,
    vegetables_tried: list[str],
) -> list[dict]:
    os.environ.setdefault("GOOGLE_API_KEY", settings.google_api_key)

    # Each agent gets its own MCP connection (separate subprocess)
    quiz_mcp = _make_mcp_toolset()
    try:
        # --- Sub-agent: quiz specialist ---
        quiz_specialist = Agent(
            name="quiz_specialist",
            model=settings.gemini_model,
            instruction=_QUIZ_INSTRUCTION,
            tools=[quiz_mcp],
        )

        # --- Orchestrator: pool generator ---
        pool_generator = Agent(
            name="pool_generator",
            model=settings.gemini_model,
            instruction=_POOL_INSTRUCTION,
            tools=[get_greeting, get_quiz_question, AgentTool(agent=quiz_specialist)],
            generate_content_config=types.GenerateContentConfig(temperature=0.9),
        )

        session_service = InMemorySessionService()
        session = await session_service.create_session(
            app_name="veggie_friend", user_id="generator", session_id="pool_gen"
        )
        runner = Runner(
            agent=pool_generator,
            app_name="veggie_friend",
            session_service=session_service,
        )

        prompt = _build_prompt(level, level_name, exposure_task, quiz_enabled, vegetables_tried)
        new_message = types.Content(role="user", parts=[types.Part(text=prompt)])

        final_text = ""
        async for event in runner.run_async(
            user_id="generator",
            session_id=session.id,
            new_message=new_message,
        ):
            if event.is_final_response() and event.content and event.content.parts:
                final_text = event.content.parts[0].text or ""
    finally:
        await quiz_mcp.close()

    return _parse_pool(final_text)


def _parse_pool(text: str) -> list[dict]:
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
    try:
        result = json.loads(text)
        if isinstance(result, list):
            return result
    except json.JSONDecodeError:
        pass
    return _fallback_pool()


def _fallback_pool() -> list[dict]:
    return [
        {"type": "1turn", "character_says": "Hi there! I'm so happy you came to visit me today!"},
        {"type": "1turn", "character_says": "Did you know veggies have all kinds of amazing shapes?"},
        {"type": "1turn", "character_says": "I love learning about veggies with you!"},
        {
            "type": "3turn",
            "character_says": "Have you ever looked at a veggie up really close?",
            "choices": ["Yes I have!", "Not yet!"],
            "reply": "Just looking is the first step — you're already so curious!",
        },
        {
            "type": "3turn",
            "character_says": "What's your favorite color? Some veggies are that color!",
            "choices": ["Red!", "Green!", "Orange!"],
            "reply": "Oh wow! There are so many veggies in that color — how cool!",
        },
        {
            "type": "1turn",
            "character_says": "Every veggie is a little adventure waiting for you!",
        },
    ]


async def generate_pool_async(level: int, vegetables_tried: list[str] | None = None) -> list[dict]:
    """Generate a pool of 6 conversation scripts for the given friendship level (async)."""
    level_name = get_friendship_name(level)
    exposure_task = get_exposure_task(level)
    quiz_enabled = can_give_quiz(level)
    try:
        return await _run_pool_agent(
            level, level_name, exposure_task, quiz_enabled, vegetables_tried or []
        )
    except Exception as e:
        logger.exception("Pool generation failed for level %s: %s", level, e)
        return _fallback_pool()
