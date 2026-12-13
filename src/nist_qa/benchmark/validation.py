import re
from collections import Counter

from ..config import CH, check, rows
from .loader import load


def balance(data):
    check(
        {x["question_id"] for x in data} == {f"Q{i:02}" for i in range(1, 21)}
        and len(data) == 20,
        "Expected Q01?Q20",
    )
    check(
        len({re.sub(r"\W", "", x["question"].casefold()) for x in data}) == 20,
        "Duplicate question",
    )
    check(
        sorted(Counter(x["category"] for x in data).values()) == [4] * 5,
        "Unbalanced categories",
    )


def validate():
    data = load()
    balance(data)
    index = {c["chunk_id"]: c for c in rows(CH)}
    for q in data:
        key = q["question_id"]
        category = q["category"]
        check(q["review_status"] == "validated", key + " needs human review")
        check(
            q["expected_behavior"]
            == {"ambiguity": "clarify", "unanswerable": "abstain"}.get(
                category, "answer"
            ),
            key,
        )
        docs = set(q["supporting_document_ids"])
        check(
            docs == {e["document_id"] for e in q["supporting_evidence"]}
            and (docs or category == "unanswerable"),
            key + " missing evidence",
        )
        if category in ["multi_hop", "conflict"]:
            check(len(docs) >= 2, key + " needs both sources")
        if category == "multi_hop":
            check(len(set(q["reasoning_hops"])) >= 2, key + " missing steps")
        for e in q["supporting_evidence"]:
            for cid in e["chunk_ids"]:
                c = index.get(cid)
                check(
                    c
                    and all(
                        c[k] == e[k]
                        for k in [
                            "document_id",
                            "source_url",
                            "section_id",
                            "section_title",
                            "page_start",
                            "page_end",
                        ]
                    )
                    and c["document_revision"] == e["publication_revision"]
                    and e["supporting_excerpt"] in c["text"],
                    key + " evidence mismatch " + cid,
                )
    return data
