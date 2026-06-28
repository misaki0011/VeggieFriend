_LEVELS = [
    (0,   "Stranger",     "Look"),
    (10,  "Curious",      "Touch"),
    (25,  "Acquaintance", "Smell"),
    (45,  "New Friend",   "Tiny Taste"),
    (70,  "Friend",       "One Bite"),
    (100, "Good Friend",  "Three Bites"),
    (140, "Close Friend", "Small Serving"),
    (190, "Best Friend",  "Full Serving"),
]

QUIZ_UNLOCK_LEVEL = 3


def calculate_level_from_xp(xp: int) -> int:
    level = 0
    for i, (threshold, _, _) in enumerate(_LEVELS):
        if xp >= threshold:
            level = i
    return level


def get_xp_threshold(level: int) -> int:
    return _LEVELS[min(level, len(_LEVELS) - 1)][0]


def get_friendship_name(level: int) -> str:
    return _LEVELS[min(level, len(_LEVELS) - 1)][1]


def get_exposure_task(level: int) -> str:
    return _LEVELS[min(level, len(_LEVELS) - 1)][2]


def xp_to_next_level(total_xp: int) -> int:
    level = calculate_level_from_xp(total_xp)
    if level >= len(_LEVELS) - 1:
        return 0
    next_threshold = _LEVELS[level + 1][0]
    return next_threshold - total_xp


def can_give_quiz(level: int) -> bool:
    return level >= QUIZ_UNLOCK_LEVEL
