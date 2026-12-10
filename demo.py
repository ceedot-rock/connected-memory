"""Side-by-side demo: the same questions asked of the Relate graph and of
flat keyword-search memory. Run:  python demo.py [--db PATH]

With no --db, the graph lives in memory and vanishes when the demo ends.
With --db memory.rl (say), the store is a single .rl file that persists;
re-running the demo re-seeds it idempotently (MERGE: no duplicates).

Output is deterministic: fixed seed order, ORDER BY in every query, fixed
note order. No LLM, no API keys, no network.
"""

import argparse
import sys

from memory_graph import flat, questions, seed, store


def run_demo(db_path=":memory:"):
    db = store.connect(db_path)
    try:
        store.seed_graph(db)
        nodes, rels = store.counts(db)
        memory = flat.FlatMemory()
        lines = []
        lines.append("Connected memory: graph recall vs flat keyword search")
        lines.append(f"Seed: {nodes} nodes, {rels} relationships, "
                     f"{len(memory.notes)} flat notes (same facts, both sides)")
        lines.append("")
        correct = 0
        for q in questions.QUESTIONS:
            graph_rows = store.answer(db, q)
            flat_notes = memory.ask(q["flat_keywords"])
            graph_ok = graph_rows == q["expected"]
            correct += int(graph_ok)
            flat_hit = any(q["flat_missing"] in note for note in flat_notes)
            lines.append(f"{q['id']}: {q['text']}")
            lines.append(f"  GRAPH [{len(graph_rows)} row(s)]: {graph_rows}")
            lines.append(f"  FLAT  [{len(flat_notes)} note(s)]:")
            for note in flat_notes:
                lines.append(f"    - {note}")
            lines.append(
                f"  verdict: graph {'CORRECT' if graph_ok else 'WRONG'}; "
                f"flat {'finds' if flat_hit else 'MISSES'} "
                f"the key fact ({q['flat_missing']!r})"
            )
            lines.append("")
        lines.append(f"Graph answers correct: {correct}/{len(questions.QUESTIONS)}")
        lines.append(
            "Flat answers: keyword search cannot join facts, so it returns "
            "the note that matches and misses the rest."
        )
        return "\n".join(lines) + "\n"
    finally:
        db.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", default=":memory:",
                        help="Relate store path (default: in-memory)")
    args = parser.parse_args(argv)
    sys.stdout.write(run_demo(args.db))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
