import re

import pandas as pd

from ..config import CTRL, check


def extract_controls(pages, doc):
    # Restrict extraction to base controls with explicit statement and discussion.
    text = ""
    offsets = []
    for p in pages:
        offsets.append((len(text), p["pdf_page"]))
        text += p["cleaned_text"] + "\n"

    def page(i):
        return max(n for offset, n in offsets if offset <= i)

    data = []
    for match in re.finditer(
        r"(?m)^([A-Z]{2}-\d+)\s+([A-Z][A-Z /,()\-&]{3,})\s+Control\s*:\s*", text
    ):
        body = text[match.end() : match.end() + 16000]
        tail = re.search(
            r"Control Enhancements:|Related Controls:|References:|\n[A-Z]{2}-\d+\s",
            body,
        )
        if not tail or "Discussion:" not in body[: tail.start()]:
            continue
        statement, discussion = body[: tail.start()].split("Discussion:", 1)
        key, title = match.groups()
        data.append(
            {
                "control_id": key,
                "control_family": key.split("-")[0],
                "control_title": title.strip(),
                "control_statement": statement.strip(),
                "discussion": discussion.strip(),
                "document_id": "DOC05",
                "publication_revision": doc["revision"],
                "section_id": key,
                "page_start": page(match.start()),
                "page_end": page(match.end() + tail.start()),
                "source_url": doc["source_url"],
                "review": "pending",
            }
        )
    check(data, "Inspect DOC05 layout and adjust extraction")
    frame = pd.DataFrame(data)
    if CTRL.exists():
        previous = pd.read_csv(CTRL, dtype=str, keep_default_na=False)
        if "validated" in previous.review.values:
            candidate = CTRL.with_name("controls_pending.csv")
            frame.to_csv(candidate, index=False)
            print("Reviewed controls preserved. Reconcile new extraction at", candidate)
            return
    frame.to_csv(CTRL, index=False)
