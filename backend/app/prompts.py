"""
20 non-clinical conversation prompts across 4 categories.
Designed to feel warm, open-ended, and natural — never like a test.
"""

PROMPT_CATEGORIES = {
    "autobiographical": {
        "name": "Memory Lane",
        "description": "Warm recollections from personal history",
        "prompts": [
            "Ask {name} to describe a place they loved as a child.",
            "Ask {name} to tell you about a favorite family meal they remember.",
            "Ask {name} to describe their first home after leaving their parents.",
            "Ask {name} to tell you about a teacher who made a difference.",
            "Ask {name} to describe what their neighborhood looked like growing up.",
        ]
    },
    "descriptive": {
        "name": "Picture This",
        "description": "Rich descriptions that reveal vocabulary and fluency",
        "prompts": [
            "Ask {name} to describe their perfect weather day, from morning to night.",
            "Ask {name} to describe a garden or outdoor place they find peaceful.",
            "Ask {name} to tell you what their kitchen looks like right now.",
            "Ask {name} to describe their favorite season and what makes it special.",
            "Ask {name} to paint a picture of a place they'd love to visit again.",
        ]
    },
    "narrative": {
        "name": "Story Time",
        "description": "Structured storytelling that reveals organization and sequencing",
        "prompts": [
            "Ask {name} to tell you about a trip that didn't go as planned.",
            "Ask {name} to walk you through how they make their favorite recipe.",
            "Ask {name} to tell you about a time they helped someone.",
            "Ask {name} to describe a holiday celebration they remember fondly.",
            "Ask {name} to tell you about a pet they've had and what it was like.",
        ]
    },
    "fluency": {
        "name": "Quick Thinking",
        "description": "Word generation tasks embedded in warm conversation",
        "prompts": [
            "Ask {name} to name as many animals as they can think of in 60 seconds.",
            "Ask {name} to list all the foods they can think of that start with the letter S.",
            "Ask {name} to name as many things you'd find in a kitchen as they can.",
            "Ask {name} to tell you all the colors they can think of and something that color.",
            "Ask {name} to name as many cities or towns they've visited as they can remember.",
        ]
    }
}


def get_prompt(prompt_id: int, person_name: str = "them") -> dict:
    """Get a specific prompt by ID (0-19), formatted with the person's name."""
    all_prompts = []
    for category_key, category in PROMPT_CATEGORIES.items():
        for prompt in category["prompts"]:
            all_prompts.append({
                "category": category_key,
                "category_name": category["name"],
                "text": prompt.format(name=person_name)
            })

    if 0 <= prompt_id < len(all_prompts):
        return {"id": prompt_id, **all_prompts[prompt_id]}
    return {"id": 0, **all_prompts[0]}


def get_all_prompts(person_name: str = "them") -> list:
    """Get all prompts formatted with the person's name."""
    result = []
    idx = 0
    for category_key, category in PROMPT_CATEGORIES.items():
        for prompt in category["prompts"]:
            result.append({
                "id": idx,
                "category": category_key,
                "category_name": category["name"],
                "text": prompt.format(name=person_name)
            })
            idx += 1
    return result
