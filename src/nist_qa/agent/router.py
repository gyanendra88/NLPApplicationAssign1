"""Query classification and tool routing.

Everything here looks only at the question text (and, for routing, the
planned step). Benchmark categories and question IDs are never read, so
the same rules apply to any new question.
"""
import re

# publications with a single edition in the corpus
SINGLE = [
    (r"800-53", "DOC05"),
    (r"800-30", "DOC06"),
    (r"800-37|risk management framework|\brmf\b", "DOC07"),
    (r"800-63|digital identity", "DOC08"),
]
# publication families where the corpus holds two editions
EDITIONS = {
    "CSF": (r"\bcsf\b|cybersecurity framework", r"\b(2\.0|1\.1)\b", {"2.0": "DOC01", "1.1": "DOC02"}),
    "SP 800-61": (r"800-61|incident (response|handling)", r"rev(?:ision)?\.?\s*(\d)\b", {"3": "DOC03", "2": "DOC04"}),
}
# SP 800-53 families only, no leading zero, not part of a CSF id such as ID.IM-04
FAMILIES = "AC AT AU CA CM CP IA IR MA MP PE PL PM PS PT RA SA SC SI SR".split()
CONTROL = re.compile(r"(?<![.\w])((?:%s)-[1-9]\d?)(?:\(\d+\))?\b" % "|".join(FAMILIES))
PRIVATE = re.compile(
    r"\bpassword\b|\bwhich (specific )?employee\b|\bexact (number|amount|figure)\b"
    r"|\blast (month|week|year)\b|\bbudget\b",
    re.I,
)
OWN_ORG = re.compile(r"\b(my|our)\b", re.I)
NEEDS_SCOPE = re.compile(r"\b(should|must|need to|have to)\b", re.I)
COMPARE = re.compile(
    r"\b(older|previous|earlier|newer|consistent|same|differ\w*|introduced|separate|changed|current)\b",
    re.I,
)


def publications(question):
    """Return (document ids in order of mention, families named without an edition)."""
    q = question.casefold()
    found, unresolved = [], []
    for family, (name, edition, docs) in EDITIONS.items():
        if not re.search(name, q):
            continue
        hits = [(m.start(), docs[m.group(1)]) for m in re.finditer(edition, q) if m.group(1) in docs]
        if hits:
            found += hits
        else:
            unresolved.append(family)
    for pattern, doc in SINGLE:
        m = re.search(pattern, q)
        if m:
            found.append((m.start(), doc))
    # order by first mention so "use A to inform B" keeps its direction
    return list(dict.fromkeys(d for _, d in sorted(found))), unresolved


def family_of(doc):
    return next((docs for _, _, docs in EDITIONS.values() if doc in docs.values()), None)


def classify(question):
    """Label the question and keep the features that led to the label."""
    docs, unresolved = publications(question)
    controls = list(dict.fromkeys(CONTROL.findall(question)))
    features = {"documents": docs, "controls": controls, "unresolved_editions": unresolved}

    if PRIVATE.search(question):
        label, why = "private_data", "asks for an organization-internal fact the public corpus cannot hold"
    elif OWN_ORG.search(question) and NEEDS_SCOPE.search(question):
        label, why = "needs_scope", "recommendation depends on the asker's own system or organization"
    elif unresolved and not docs:
        label, why = "ambiguous_edition", f"{', '.join(unresolved)} named without an edition"
    elif any(family_of(d) for d in docs) and (
        len({d for d in docs if family_of(d)}) > 1 or COMPARE.search(question)
    ):
        label, why = "edition_comparison", "compares editions of the same publication"
    elif controls:
        label, why = "control_lookup", f"names control {', '.join(controls)}"
    elif len(docs) > 1:
        label, why = "multi_hop", f"links {len(docs)} publications"
    elif docs:
        label, why = "single_document", f"targets {docs[0]}"
    else:
        label, why = "open", "no publication named"
    return {"label": label, "reason": why, **features}


def route(step):
    """Pick tools for one step.

    Control IDs go to the structured lookup. Short queries made of
    identifiers suit BM25. Everything else gets both sparse and dense
    search, fused later with RRF, because wording in NIST text varies.
    """
    if step.control_id:
        return ["control_lookup"]
    words = re.findall(r"[a-z]{4,}", step.query.casefold())
    if len(words) <= 3:
        return ["sparse_search"]
    return ["sparse_search", "dense_search"]
