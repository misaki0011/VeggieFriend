import random

_GREETINGS_BY_LEVEL = [
    "Oh! A visitor! I'm Maitake the mushroom. Nice to meet you!",
    "Hey there! I've been waiting for you! Want to learn about yummy veggies?",
    "You're back! I missed you! Did you try smelling any vegetables today?",
    "Hi, new friend! I'm so happy you're here! Ready for a tiny taste adventure?",
    "Welcome back, friend! You're getting so brave with veggies!",
    "Good friend! You make me so happy! What tasty veggie did you try today?",
    "My close friend! I'm so proud of you — you're almost a veggie champion!",
    "BEST FRIEND! You're amazing! You've done it — a real veggie hero!",
]

_QUIZ_BANK = [
    {
        "question": "What color is a carrot?",
        "choices": ["Orange", "Blue", "Purple"],
        "correct_answer": "Orange",
    },
    {
        "question": "Which vegetable is also called a 'tree' because it looks like a tiny one?",
        "choices": ["Broccoli", "Carrot", "Potato"],
        "correct_answer": "Broccoli",
    },
    {
        "question": "What vegetable do rabbits love to eat?",
        "choices": ["Carrot", "Onion", "Mushroom"],
        "correct_answer": "Carrot",
    },
    {
        "question": "Which veggie makes you strong and is dark green and leafy?",
        "choices": ["Spinach", "Corn", "Tomato"],
        "correct_answer": "Spinach",
    },
    {
        "question": "What vegetable is yellow and grows in a big cob?",
        "choices": ["Corn", "Pumpkin", "Cabbage"],
        "correct_answer": "Corn",
    },
    {
        "question": "Which veggie is round, red, and goes in salads?",
        "choices": ["Tomato", "Eggplant", "Beetroot"],
        "correct_answer": "Tomato",
    },
    {
        "question": "What do you call a mushroom with a big round cap?",
        "choices": ["Button mushroom", "Carrot", "Zucchini"],
        "correct_answer": "Button mushroom",
    },
    {
        "question": "Which vegetable is purple and shaped like a teardrop?",
        "choices": ["Eggplant", "Grape", "Plum"],
        "correct_answer": "Eggplant",
    },
]


def get_greeting(level: int) -> str:
    """Return a pre-written, level-appropriate opening line for Maitake.
    Use this when writing a 1turn script that opens the conversation —
    it ensures the tone matches the friendship level without guessing.
    level 0 = Stranger, 7 = Best Friend."""
    idx = min(level, len(_GREETINGS_BY_LEVEL) - 1)
    return _GREETINGS_BY_LEVEL[idx]


def get_quiz_question(level: int) -> dict:
    """Return a pre-written, age-tested quiz question from the approved quiz bank.
    Use this for quiz scripts when no specific vegetables have been tried yet,
    or as a safe fallback. Returns a dict with 'question' (str), 'choices' (list of str),
    and 'correct_answer' (str). The correct_answer must appear exactly in choices."""
    pool = _QUIZ_BANK[: min(level * 2 + 2, len(_QUIZ_BANK))]
    q = random.choice(pool)
    choices = q["choices"][:]
    random.shuffle(choices)
    return {
        "question": q["question"],
        "choices": choices,
        "correct_answer": q["correct_answer"],
    }
