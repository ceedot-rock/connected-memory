"""The demo's questions. Each one needs at least two hops through the
graph, and each has a hand-computed expected answer. ``flat_keywords``
are the words a keyword search would use; ``flat_missing`` is the key
fact the flat baseline cannot return for that question, asserted by the
test suite. Every query ends in ORDER BY (or returns a single row) so
results are deterministic.
"""

QUESTIONS = [
    {
        "id": "Q1",
        "text": "Who made the decision to delay the Atlas launch?",
        "cypher": (
            "MATCH (d:Decision)-[:ABOUT]->(j:Project {name: $project}) "
            "WHERE d.summary CONTAINS $word "
            "MATCH (d)-[:MADE_BY]->(p:Person) "
            "RETURN p.name AS person"
        ),
        "params": {"project": "Atlas", "word": "delay"},
        "expected": [{"person": "Mara"}],
        "flat_keywords": ["delay", "Atlas"],
        "flat_missing": "Mara",
    },
    {
        "id": "Q2",
        "text": "Which project does Ravi reach only through someone he knows?",
        "cypher": (
            "MATCH (r:Person {name: $person})-[:KNOWS]->(p:Person)"
            "-[:WORKS_ON]->(j:Project) "
            "WHERE NOT (r)-[:WORKS_ON]->(j) "
            "RETURN DISTINCT j.name AS project ORDER BY project"
        ),
        "params": {"person": "Ravi"},
        "expected": [{"project": "Atlas"}],
        "flat_keywords": ["Ravi"],
        "flat_missing": "Atlas",
    },
    {
        "id": "Q3",
        "text": "Which decision superseded the decision to use SQLite for Beacon?",
        "cypher": (
            "MATCH (old:Decision)-[:ABOUT]->(j:Project {name: $project}) "
            "WHERE old.summary CONTAINS $word "
            "MATCH (new:Decision)-[:SUPERSEDES]->(old) "
            "RETURN new.id AS id, new.summary AS summary"
        ),
        "params": {"project": "Beacon", "word": "SQLite"},
        "expected": [
            {
                "id": "D3",
                "summary": "Beacon's local store moves to an embedded graph engine.",
            }
        ],
        "flat_keywords": ["SQLite", "Beacon"],
        "flat_missing": "embedded graph engine",
    },
    {
        "id": "Q4",
        "text": "Who else works on a project affected by a decision Mara made?",
        "cypher": (
            "MATCH (m:Person {name: $person})<-[:MADE_BY]-(d:Decision)"
            "-[:ABOUT]->(j:Project)<-[:WORKS_ON]-(p:Person) "
            "WHERE p.name <> $person "
            "RETURN DISTINCT p.name AS person ORDER BY person"
        ),
        "params": {"person": "Mara"},
        "expected": [{"person": "June"}],
        "flat_keywords": ["Mara"],
        "flat_missing": "June",
    },
    {
        "id": "Q5",
        "text": "Who can Ravi reach through chains of people who know each other?",
        "cypher": (
            "MATCH (r:Person {name: $person})-[:KNOWS]->+(p:Person) "
            "RETURN DISTINCT p.name AS person ORDER BY person"
        ),
        "params": {"person": "Ravi"},
        "expected": [{"person": "June"}, {"person": "Theo"}],
        "flat_keywords": ["Ravi"],
        "flat_missing": "Theo",
    },
]
