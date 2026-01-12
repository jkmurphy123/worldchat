from __future__ import annotations

SECTIONS = [
    ("overview", "World Overview"),
    ("tone", "Tone & Themes"),
    ("constraints", "Rules & Constraints"),
    ("places", "Places"),
    ("characters", "Characters"),
    ("relationships", "Relationships"),
    ("factions", "Factions & Power"),
    ("daily_life", "Daily Life"),
    ("conflicts", "Conflicts & Hooks"),
]

# task_id, section_id, title, priority(0-100), allow_creativity
TASKS = [
    ("overview.blurb", "overview", "Capture a 2-3 sentence world blurb", 90, False),
    ("overview.expand", "overview", "Expand blurb into structured world fields", 85, True),

    ("tone.keywords", "tone", "Capture tone keywords and avoids", 80, False),

    ("constraints.rules", "constraints", "Capture hard constraints (tech/magic/rules)", 70, False),

    ("places.seed", "places", "Propose 2-3 anchor places", 75, True),

    ("characters.seed", "characters", "Propose 2-3 anchor characters", 75, True),
]
