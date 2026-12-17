"""Turns a classified question into ordered retrieval steps.

Later steps can depend on earlier ones: their query is only finished at
run time, from terms found in the evidence the earlier step returned.
"""
import re
from collections import Counter

from .router import CONTROL, family_of
from .state import Step

NAMES = {
    "DOC01": "CSF 2.0",
    "DOC02": "CSF 1.1",
    "DOC03": "SP 800-61 Rev. 3",
    "DOC04": "SP 800-61 Rev. 2",
    "DOC05": "SP 800-53 Rev. 5",
    "DOC06": "SP 800-30 Rev. 1",
    "DOC07": "SP 800-37 Rev. 2",
    "DOC08": "SP 800-63-4",
}
STOP = set(
    """a an and are as at be by can could do does for from how in into is it its
    of on or that the their them then this to use used using what when which with
    within would should explain described nist rev publication organization
    organizations information systems system may also these those such other more""".split()
)


def plan(question, classification):
    """Return the initial list of steps. Empty for clarify/abstain routes."""
    label = classification["label"]
    docs = classification["documents"]
    if label in ("private_data", "needs_scope"):
        return []
    if label == "ambiguous_edition":
        # one probe to see which editions actually answer, then clarify
        return [Step(goal="find which editions discuss this", query=question)]
    if label == "control_lookup":
        return [
            Step(goal=f"read control {c}", query=c, control_id=c)
            for c in classification["controls"]
        ]
    if label == "edition_comparison":
        family = family_of(docs[0])
        return [
            Step(goal="retrieve this edition's position", query=question, document_id=d)
            for d in sorted(family.values())
        ]
    if label == "multi_hop":
        steps = [Step(goal="retrieve the first part", query=question, document_id=docs[0])]
        for d in docs[1:]:
            steps.append(
                Step(
                    goal=f"search with terms found in step {len(steps)}",
                    query=question,
                    document_id=d,
                    depends_on=len(steps) - 1,
                )
            )
        return steps
    return [
        Step(goal="retrieve evidence", query=question, document_id=docs[0] if docs else None)
    ]


def key_terms(hits, question, n=6):
    """Most frequent content words in the hits that the question did not already use."""
    asked = set(re.findall(r"[a-z]+", question.casefold()))
    words = Counter(
        w
        for h in hits[:3]
        for w in re.findall(r"[a-z]{4,}", h.text.casefold())
        if w not in STOP and w not in asked
    )
    return [w for w, _ in words.most_common(n)]


def controls_in(hits):
    found = Counter(m for h in hits for m in CONTROL.findall(h.text))
    return [c for c, _ in found.most_common()]


def finish_query(step, state):
    """Complete a dependent step's query from the evidence of the step it relies on."""
    if step.depends_on is None:
        return step.query
    earlier = state.found.get(step.depends_on, [])
    terms = key_terms(earlier, state.question)
    return f"{state.question} {' '.join(terms)}".strip()


def reformulate(step, question):
    """Second try for a step that found nothing useful: keep only content words."""
    words = [w for w in re.findall(r"[A-Za-z0-9.-]+", question) if w.casefold() not in STOP]
    return " ".join(words)


def plan_text(steps):
    out = []
    for i, s in enumerate(steps, 1):
        where = f" in {NAMES[s.document_id]}" if s.document_id else ""
        dep = f" (needs step {s.depends_on + 1})" if s.depends_on is not None else ""
        out.append(f"{i}. {s.goal}{where}{dep}")
    return out


def editions_in(hits):
    seen = {}
    for h in hits:
        if family_of(h.document_id):
            seen.setdefault(h.document_id, NAMES[h.document_id])
    return seen

