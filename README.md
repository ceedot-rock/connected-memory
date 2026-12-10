# Connected Memory: multi-hop agent recall on Relate

An agent's long-term memory should answer questions that span several
facts: who decided what, what superseded it, who is reachable through
whom. Flat notes searched by keyword cannot join facts, so they return
the note that matches and miss the rest — including stale answers when a
decision has been superseded.

This demo stores the same facts twice — once as a Relate graph, once as
plain-text notes — and asks both sides the same five questions. The
graph answers all five; keyword search misses the key fact on all five.
The seed data is a small fictional team (11 nodes, 17 relationships, 17
notes). Nothing here is a benchmark, and no number beyond those seed
counts is claimed.

## What it does

- Seeds a Relate graph with people, projects, and decisions, linked by
  `WORKS_ON`, `KNOWS`, `MADE_BY`, `ABOUT`, and `SUPERSEDES`.
- Renders the identical facts as flat notes (parity by construction: the
  notes are generated from the same seed structures as the graph).
- Asks five multi-hop questions of both sides and prints the answers
  side by side, with a verdict per question.

## Why it is useful

Agent memory is a join problem, not a search problem. A question like
"which decision superseded the SQLite decision for Beacon?" needs a
traversal (`SUPERSEDES` edge), and "who can Ravi reach through chains of
people who know each other?" needs a transitive path. A graph answers
both directly in Cypher; a keyword index cannot, even when it holds every
fact. This demo makes that structural difference visible on a dataset
small enough to check by hand.

## Setup

Requires Python 3.12 (3.10+ should work; tested on 3.12.3) and pip.
No server, no account, no API key, no network at run time.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

That installs one dependency, `relate-db==1.4.0`, the embedded Relate
engine (Apache-2.0). The demo imports nothing else.

## Run the demo

```bash
.venv/bin/python demo.py
```

Output: the seed counts, then each question with the graph answer, the
flat notes returned, and a verdict. Expected tail line:
`Graph answers correct: 5/5`. Output is deterministic — run it twice,
get byte-identical text.

To persist the graph in a single file instead of memory:

```bash
.venv/bin/python demo.py --db memory.rl
```

Re-running re-seeds idempotently (`MERGE`: no duplicate nodes or
relationships). Open the store read-only with any Relate tool, e.g. the
`relate` CLI: `relate --database ./memory.rl --read-only "MATCH (n) RETURN count(n)"`.

## Run the tests

```bash
.venv/bin/python run_tests.py
```

15 tests, stdlib `unittest` only. They prove, from hand-computed
expectations (not from recorded output):

- seed counts: 11 nodes, 17 relationships, 17 notes;
- seeding twice changes nothing (idempotent `MERGE`);
- all five graph answers equal the hand-computed expected rows;
- the flat baseline misses the key fact on all five questions, while
  holding the same information (every name and decision id appears in
  some note);
- empty-store and unknown-person queries return empty, without errors;
- removing the `SUPERSEDES` edge breaks Q3, and removing `KNOWS`
  edges breaks Q2/Q5 — the answers come from traversal, not hardcoding;
- a `.rl` file round-trips across close/reopen with identical answers;
- a read-only open rejects writes and still reads;
- demo output is byte-identical across runs and reports 5/5.

The suite was mutation-checked: deleting the `SUPERSEDES` write from the
seed makes 5 tests fail.

## Relate capabilities used

- Embedded in-process Cypher engine (Python `relate.connect`, no server)
- Idempotent writes with `MERGE`, parameter binding, `UNWIND` batch writes
- Quantified path patterns (`-[:KNOWS]->+`) for transitive reachability
- Read-only opens that reject writes
- Single-file `.rl` persistence across close/reopen

## Third-party and AI tools used

- `relate-db` 1.4.0 (Relate by Neo4j, Apache-2.0) — the only dependency.
- Python standard library only beyond that.
- This project was built with significant AI assistance (Muse, an AI
  coding agent, wrote the code, tests, and docs from a human-approved
  concept). No LLM or paid service is used at run time: the demo runs
  entirely offline with zero credentials, so there is no key to enter
  and no provider or model to configure. A judge needs nothing but
  Python and pip.

## Contest submission notes

Built for the Relate by Neo4j Hackathon (deadline December 11, 2026,
6:00 PM PST). New project, started November 29, 2026. Meaningful use of
Relate: the graph is the memory — every answer is a Cypher traversal.
License: MIT. Video script: see `DEMO_SCRIPT.md` (not yet recorded).
