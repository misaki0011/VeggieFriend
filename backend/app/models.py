from pydantic import BaseModel


class QuizQuestion(BaseModel):
    question: str
    choices: list[str]
    correct_answer: str


class ChatRequest(BaseModel):
    selected_choice: str | None = None


class ChatResponse(BaseModel):
    character_says: str
    choices: list[str]
    is_quiz: bool = False
    correct_answer: str | None = None


class XPRequest(BaseModel):
    amount: int
    veggie_name: str | None = None


class FriendshipInfo(BaseModel):
    level: int
    name: str
    total_xp: int
    xp_to_next: int
    exposure_task: str
    quiz_enabled: bool


class StateResponse(BaseModel):
    child_name: str
    child_age: int
    character_name: str
    character_image: str
    friendship: FriendshipInfo
    vegetables_tried: list[str] = []


class XPResponse(StateResponse):
    level_up: bool
    new_task: str | None = None
