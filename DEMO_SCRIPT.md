# Demo video script — "Connected Memory" (≤ 2:00, target ~1:50)

Do NOT record until the repo is public and the demo has been re-run
fresh. Record the terminal only (no facecam needed); narration is
voiceover. Every number spoken appears in the test suite.

## Shot 1 — Hook: flat memory fails (0:00–0:20)

- Visual: terminal showing the 17 flat notes (or 3 of them, scrolled).
- Narration: "An agent's memory is usually a pile of notes. Ask it who
  decided to delay the Atlas launch, and keyword search hands you the
  note about the delay — with no name on it. The fact is in the notes.
  The answer isn't. Memory is a join problem, not a search problem."

## Shot 2 — The graph (0:20–0:45)

- Visual: `demo.py` starting; seed line "11 nodes, 17 relationships,
  17 flat notes (same facts, both sides)". Briefly show `seed.py` and
  one Cypher query from `questions.py`.
- Narration: "Same facts, stored as a graph in Relate — people,
  projects, decisions, and the edges between them. Embedded, one file,
  no server. Eleven nodes, seventeen relationships, and seventeen flat
  notes holding the identical facts."

## Shot 3 — Three questions, side by side (0:45–1:30)

- Visual: demo output for Q1, Q3, Q5, one at a time, cursor pausing on
  each verdict line.
- Narration (Q1): "Who made the delay decision? The graph follows the
  edge and says Mara. Keyword search returns the note — no name."
- Narration (Q3): "Which decision superseded the SQLite decision?
  The graph follows the supersedes edge to the current decision.
  Keyword search returns the old one. Stale."
- Narration (Q5): "Who can Ravi reach through chains of acquaintances?
  The graph walks the path: June, then Theo. Keyword search never
  leaves Ravi's own notes."
- On-screen text after the third: "Graph 5/5. Flat misses the key fact
  on all five."

## Shot 4 — Proof, not vibes (1:30–1:50)

- Visual: `run_tests.py` running, "Ran 15 tests ... OK". Show the
  mutant-check lines from the README briefly (optional).
- Narration: "Fifteen tests, all from hand-computed expectations.
  Delete one edge type and the questions that need it fail — the
  answers come from traversal, not from memorized rows."

## Close (1:50–2:00)

- Visual: repo README + "relate-db, one dependency, runs offline,
  no keys."
- Narration: "Connected memory. Same facts, joined. Code and tests in
  the repo."

## Production checklist (before recording)

- [ ] Fresh clone/venv: `pip install -r requirements.txt`, `run_tests.py` green.
- [ ] `demo.py` output re-verified 5/5 on the recording machine.
- [ ] Terminal font large enough to read at 1080p; no secrets or
      unrelated windows visible (demo needs none: no keys, no logins).
- [ ] Captions added; keep total runtime under 2:00.
- [ ] Upload unlisted-or-public per the submitter's choice; link goes in
      the Devpost submission, repo stays public with the `relate` topic.
