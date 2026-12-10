"""Relate-backed memory: write seed facts into an embedded graph, read them
back with Cypher. No server, no network, no credentials: the database is
either in-memory or a single `.rl` file.

Relate capabilities used here (all from the official Python embedding):
- embedded in-process Cypher engine via ``relate.connect``
- idempotent writes via ``MERGE``
- parameter binding (``$name``) and ``UNWIND`` batch writes
- quantified path patterns (``-[:KNOWS]->+``) for transitive reachability
- read-only opens that reject writes
- single-file ``.rl`` persistence across close/reopen
"""

import relate

from . import seed


def connect(path=":memory:", read_only=False):
    """Open a Relate store. ``:memory:`` is ephemeral; any other path is a
    directory or single ``.rl`` file that persists across close/reopen."""
    return relate.connect(path, read_only=read_only)


def seed_graph(db):
    """Write every seed fact with MERGE, so seeding twice changes nothing.
    One statement per ``execute`` call: Relate rejects multi-statement input.
    """
    db.execute(
        "UNWIND $people AS p MERGE (:Person {name: p.name, role: p.role})",
        {"people": seed.PEOPLE},
    )
    db.execute(
        "UNWIND $projects AS j MERGE (:Project {name: j.name, status: j.status})",
        {"projects": seed.PROJECTS},
    )
    db.execute(
        "UNWIND $decisions AS d "
        "MERGE (:Decision {id: d.id, summary: d.summary, date: d.date})",
        {"decisions": seed.DECISIONS},
    )
    db.execute(
        "UNWIND $rows AS r "
        "MATCH (p:Person {name: r[0]}), (j:Project {name: r[1]}) "
        "MERGE (p)-[:WORKS_ON {since: r[2]}]->(j)",
        {"rows": [list(r) for r in seed.WORKS_ON]},
    )
    db.execute(
        "UNWIND $rows AS r "
        "MATCH (a:Person {name: r[0]}), (b:Person {name: r[1]}) "
        "MERGE (a)-[:KNOWS]->(b)",
        {"rows": [list(r) for r in seed.KNOWS]},
    )
    db.execute(
        "UNWIND $rows AS r "
        "MATCH (d:Decision {id: r[0]}), (p:Person {name: r[1]}) "
        "MERGE (d)-[:MADE_BY]->(p)",
        {"rows": [list(r) for r in seed.MADE_BY]},
    )
    db.execute(
        "UNWIND $rows AS r "
        "MATCH (d:Decision {id: r[0]}), (j:Project {name: r[1]}) "
        "MERGE (d)-[:ABOUT]->(j)",
        {"rows": [list(r) for r in seed.ABOUT]},
    )
    db.execute(
        "UNWIND $rows AS r "
        "MATCH (n:Decision {id: r[0]}), (o:Decision {id: r[1]}) "
        "MERGE (n)-[:SUPERSEDES]->(o)",
        {"rows": [list(r) for r in seed.SUPERSEDES]},
    )


def counts(db):
    """Return (node_count, relationship_count) for the whole store."""
    nodes = db.execute("MATCH (n) RETURN count(n) AS n").fetchone()["n"]
    rels = db.execute("MATCH ()-[r]->() RETURN count(r) AS n").fetchone()["n"]
    return nodes, rels


def answer(db, question):
    """Run one question's Cypher and return its rows as plain dicts,
    in the deterministic order the query specifies."""
    rows = db.execute(question["cypher"], question.get("params", {})).fetchall()
    return [dict(r) for r in rows]
