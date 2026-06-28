_SCRIPTS: dict[int, dict] = {
    1: {
        "type": "3turn",
        "turn": 1,
        "character_says": "You came back! Have you ever looked at a veggie really closely?",
        "choices": ["Yes I have!", "Not really…"],
        "reply": "Just looking is the first step — and you're already so brave!",
    },
    2: {
        "type": "1turn",
        "character_says": "We're acquaintances now! Next time, try touching a veggie — it might feel smooth or bumpy!",
    },
    3: {
        "type": "3turn",
        "turn": 1,
        "character_says": "NEW FRIEND! Can you try smelling a veggie next?",
        "choices": ["I'll try!", "Smelling sounds scary…"],
        "reply": "Even a tiny sniff counts! You can do it, new friend!",
    },
    4: {
        "type": "3turn",
        "turn": 1,
        "character_says": "Real FRIENDS now! Friends share secrets — what color is broccoli?",
        "choices": ["Green!", "I don't know!"],
        "reply": "Yes! Green means packed with vitamins — tiny superheroes for your body!",
    },
    5: {
        "type": "1turn",
        "character_says": "GOOD FRIENDS! You've been SO brave trying veggies! I'm the happiest mushroom in the world!",
    },
    6: {
        "type": "3turn",
        "turn": 1,
        "character_says": "CLOSE FRIENDS! You've come so far! Are you proud of yourself?",
        "choices": ["Yes, I am!", "A little bit…"],
        "reply": "You SHOULD be! Every tiny step makes me so proud of you!",
    },
    7: {
        "type": "3turn",
        "turn": 1,
        "character_says": "BEST FRIEND!! You did it! You're a veggie champion! How do you feel?",
        "choices": ["Amazing!", "So proud!"],
        "reply": "You should be SO proud! I'll always be here cheering you on, best friend!",
    },
}


def get_level_up_script(new_level: int) -> dict | None:
    """Return a fresh copy of the scripted conversation for levelling up to new_level."""
    script = _SCRIPTS.get(new_level)
    return dict(script) if script else None
