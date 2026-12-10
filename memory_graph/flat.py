"""Flat-memory baseline: the same facts as the graph, as plain-text notes,
searched by keyword. This is the honest comparison: a keyword search can
only return the notes that mention the words asked about. It cannot join
two notes, follow a supersedes link, or walk a chain of people. Where the
graph answers by traversal, the flat baseline returns whatever the
keywords happen to match -- including stale facts.

Notes are rendered from the same seed structures as the graph, so the two
memories hold identical information and differ only in structure.
"""

from . import seed


def build_notes():
    """Render one note per fact. Order is fixed: decisions, authorship,
    assignments, acquaintances, supersession."""
    notes = []
    project_of = dict(seed.ABOUT)
    for d in seed.DECISIONS:
        notes.append(
            f"{d['id']} ({d['date']}): {d['summary']} "
            f"[about {project_of[d['id']]}]"
        )
    for decision_id, person in seed.MADE_BY:
        notes.append(f"{person} authored decision {decision_id}.")
    for person, project, since in seed.WORKS_ON:
        notes.append(f"{person} works on {project} since {since}.")
    for knower, known in seed.KNOWS:
        notes.append(f"{knower} knows {known}.")
    for newer, older in seed.SUPERSEDES:
        notes.append(f"{newer} supersedes {older}.")
    return notes


class FlatMemory:
    """Keyword search over notes. ``ask`` returns every note containing
    ALL keywords (case-insensitive substring match), in note order."""

    def __init__(self, notes=None):
        self.notes = list(notes) if notes is not None else build_notes()

    def ask(self, keywords):
        words = [w.lower() for w in keywords]
        return [
            note
            for note in self.notes
            if all(w in note.lower() for w in words)
        ]
