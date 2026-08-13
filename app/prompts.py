from __future__ import annotations

# Data-driven prompt definitions, shared by the entry form template and the
# submit handler. Each field's `key` is what gets stored in the entry's JSON.
#
# "multi_choice" options are filled in dynamically at request time from the
# user's virtue catalog (see main.py). "virtue_scale" has no static options —
# it renders one 1-5 rating row per virtue the user focused on that morning.

MORNING_PROMPTS = [
    {
        "key": "virtue_focus",
        "type": "multi_choice",
        "question": "Which virtues will you focus on today?",
        "hint": "Pick up to 3.",
        "max_items": 3,
        "options": [],
    },
    {
        "key": "meditation",
        "type": "text",
        "question": "A thought to meditate on",
        "hint": "A line, quote, or idea to carry with you today.",
    },
    {
        "key": "improve_today",
        "type": "short_text",
        "question": "One thing to improve today",
    },
]

EVENING_PROMPTS = [
    {
        "key": "virtue_ratings",
        "type": "virtue_scale",
        "question": "How did you do on today's virtues?",
        "hint": "Rate yourself 1-5 on each.",
        "max": 5,
    },
    {
        "key": "day_quality",
        "type": "choice",
        "question": "How was today, overall?",
        "options": ["Good", "Mixed", "Bad"],
    },
    {
        "key": "errors_made",
        "type": "chips",
        "question": "Any errors or missteps today?",
        "hint": "Quick tags. Press Enter to add — leave blank if none.",
        "max_items": 10,
    },
    {
        "key": "lesson_learned",
        "type": "text",
        "question": "What did you learn?",
    },
    {
        "key": "day_summary",
        "type": "short_text",
        "question": "Sum up today in one sentence",
    },
]

SESSION_META = {
    "morning": {
        "title": "Morning Focus",
        "accent": "am",
        "cta": "Set my focus",
        "prompts": MORNING_PROMPTS,
    },
    "evening": {
        "title": "Evening Reflection",
        "accent": "pm",
        "cta": "Close the day",
        "prompts": EVENING_PROMPTS,
    },
}
