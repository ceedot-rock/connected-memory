"""Tests that prove the demo's behavior. Every expectation below is
hand-computed from memory_graph/seed.py, not copied from a run's output:
if the seed changes, these tests must be recomputed by hand too.

Run:  python run_tests.py        (or: python -m unittest discover -s tests -v)
"""

import contextlib
import io
import os
import tempfile
import unittest

import relate

from memory_graph import flat, questions, seed, store


def fresh_db():
    db = store.connect(":memory:")
    store.seed_graph(db)
    return db


class TestSeedCounts(unittest.TestCase):
    def test_hand_computed_counts(self):
        db = fresh_db()
        try:
            self.assertEqual(store.counts(db), (11, 17))
        finally:
            db.close()

    def test_flat_note_count(self):
        self.assertEqual(len(flat.build_notes()), 17)

    def test_seed_is_idempotent(self):
        db = store.connect(":memory:")
        try:
            store.seed_graph(db)
            store.seed_graph(db)
            self.assertEqual(store.counts(db), (11, 17))
        finally:
            db.close()


class TestQuestions(unittest.TestCase):
    def test_each_answer_matches_hand_computed_expectation(self):
        db = fresh_db()
        try:
            for q in questions.QUESTIONS:
                with self.subTest(q=q["id"]):
                    self.assertEqual(store.answer(db, q), q["expected"])
        finally:
            db.close()

    def test_flat_baseline_misses_every_key_fact(self):
        memory = flat.FlatMemory()
        for q in questions.QUESTIONS:
            with self.subTest(q=q["id"]):
                notes = memory.ask(q["flat_keywords"])
                self.assertTrue(notes, "baseline must return something")
                self.assertFalse(
                    any(q["flat_missing"] in n for n in notes),
                    f"flat unexpectedly contains {q['flat_missing']!r}",
                )

    def test_flat_notes_hold_the_same_information(self):
        """Parity: every name and decision id in the graph appears in
        some flat note. The flat baseline fails on joins, not on missing
        facts."""
        notes = "\n".join(flat.build_notes())
        for person in seed.PEOPLE:
            self.assertIn(person["name"], notes)
        for project in seed.PROJECTS:
            self.assertIn(project["name"], notes)
        for decision in seed.DECISIONS:
            self.assertIn(decision["id"], notes)

    def test_empty_store_answers_empty(self):
        db = store.connect(":memory:")
        try:
            for q in questions.QUESTIONS:
                with self.subTest(q=q["id"]):
                    self.assertEqual(store.answer(db, q), [])
        finally:
            db.close()

    def test_unknown_person_answers_empty(self):
        db = fresh_db()
        try:
            q2 = dict(questions.QUESTIONS[1], params={"person": "Nobody"})
            q5 = dict(questions.QUESTIONS[4], params={"person": "Nobody"})
            self.assertEqual(store.answer(db, q2), [])
            self.assertEqual(store.answer(db, q5), [])
        finally:
            db.close()


class TestTraversalIsReal(unittest.TestCase):
    """Mutant checks: remove one edge type and the question that needs
    it must change. This proves the answers come from graph traversal,
    not from hardcoded rows."""

    def test_q3_needs_the_supersedes_edge(self):
        db = fresh_db()
        try:
            db.execute("MATCH ()-[r:SUPERSEDES]->() DELETE r")
            q3 = questions.QUESTIONS[2]
            self.assertEqual(store.answer(db, q3), [])
            # The rest of the graph is untouched: Q1 still answers.
            self.assertEqual(
                store.answer(db, questions.QUESTIONS[0]),
                questions.QUESTIONS[0]["expected"],
            )
        finally:
            db.close()

    def test_q5_needs_the_knows_edges(self):
        db = fresh_db()
        try:
            db.execute("MATCH ()-[r:KNOWS]->() DELETE r")
            q5 = questions.QUESTIONS[4]
            self.assertEqual(store.answer(db, q5), [])
            q2 = questions.QUESTIONS[1]
            self.assertEqual(store.answer(db, q2), [])
        finally:
            db.close()


class TestPersistence(unittest.TestCase):
    def test_file_store_round_trips(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "memory.rl")
            db = store.connect(path)
            store.seed_graph(db)
            self.assertEqual(store.counts(db), (11, 17))
            db.close()
            self.assertTrue(os.path.exists(path))
            db2 = store.connect(path)
            try:
                self.assertEqual(store.counts(db2), (11, 17))
                for q in questions.QUESTIONS:
                    with self.subTest(q=q["id"]):
                        self.assertEqual(store.answer(db2, q), q["expected"])
            finally:
                db2.close()

    def test_readonly_open_rejects_writes_but_reads(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "memory.rl")
            db = store.connect(path)
            store.seed_graph(db)
            db.close()
            ro = store.connect(path, read_only=True)
            try:
                self.assertEqual(
                    store.answer(ro, questions.QUESTIONS[0]),
                    questions.QUESTIONS[0]["expected"],
                )
                with self.assertRaises(relate.OperationalError):
                    ro.execute("CREATE (:Person {name: 'Mallory'})")
            finally:
                ro.close()


class TestDemo(unittest.TestCase):
    def test_demo_output_is_deterministic(self):
        import demo

        out1 = demo.run_demo()
        out2 = demo.run_demo()
        self.assertEqual(out1, out2)

    def test_demo_reports_five_of_five(self):
        import demo

        out = demo.run_demo()
        self.assertIn("Graph answers correct: 5/5", out)
        self.assertIn("11 nodes, 17 relationships, 17 flat notes", out)

    def test_demo_prints_without_crashing(self):
        import demo

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(demo.main([]), 0)
        self.assertIn("Q1:", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
