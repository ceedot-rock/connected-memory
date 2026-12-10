"""Seed facts for the connected-memory demo.

Every fact here is fictional and invented for this demo. The same facts feed
both the Relate graph (structured) and the flat notes (unstructured), so the
two memories hold identical information and differ only in structure. That
parity-by-construction is what makes the side-by-side comparison honest:
anything the flat baseline misses, it misses because it cannot join facts,
not because the fact was never recorded.
"""

PEOPLE = [
    {"name": "Mara", "role": "tech lead"},
    {"name": "Ravi", "role": "engineer"},
    {"name": "June", "role": "engineer"},
    {"name": "Theo", "role": "maintainer"},
]

PROJECTS = [
    {"name": "Atlas", "status": "active"},
    {"name": "Beacon", "status": "active"},
    {"name": "Cinder", "status": "paused"},
]

DECISIONS = [
    {
        "id": "D1",
        "summary": "The Atlas launch is delayed by two weeks.",
        "date": "2026-10-03",
    },
    {
        "id": "D2",
        "summary": "Beacon's local store uses SQLite.",
        "date": "2026-09-14",
    },
    {
        "id": "D3",
        "summary": "Beacon's local store moves to an embedded graph engine.",
        "date": "2026-11-02",
    },
    {
        "id": "D4",
        "summary": "Cinder is paused until Q1.",
        "date": "2026-10-20",
    },
]

# (person, project, since)
WORKS_ON = [
    ("Mara", "Atlas", 2024),
    ("Ravi", "Beacon", 2025),
    ("June", "Beacon", 2025),
    ("June", "Atlas", 2026),
    ("Theo", "Cinder", 2023),
]

# (knower, known)
KNOWS = [
    ("Ravi", "June"),
    ("Mara", "Ravi"),
    ("June", "Theo"),
]

# (decision_id, person)
MADE_BY = [
    ("D1", "Mara"),
    ("D2", "Ravi"),
    ("D3", "June"),
    ("D4", "Theo"),
]

# (decision_id, project)
ABOUT = [
    ("D1", "Atlas"),
    ("D2", "Beacon"),
    ("D3", "Beacon"),
    ("D4", "Cinder"),
]

# (newer_decision_id, older_decision_id)
SUPERSEDES = [
    ("D3", "D2"),
]

# Hand-computed totals, asserted by the test suite.
EXPECTED_NODE_COUNT = 11  # 4 people + 3 projects + 4 decisions
EXPECTED_REL_COUNT = 17  # 5 WORKS_ON + 3 KNOWS + 4 MADE_BY + 4 ABOUT + 1 SUPERSEDES
EXPECTED_NOTE_COUNT = 17  # one flat note per relationship-or-decision fact
