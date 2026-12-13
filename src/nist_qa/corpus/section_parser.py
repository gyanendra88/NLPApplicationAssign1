import re

HEADING = re.compile(
    r"^(\d+(?:\.\d+)*|[A-Z]{2}-\d+|Appendix [A-Z])\.?\s+([A-Z].{2,100})$"
)


def sections(page, bookmarks):
    current = ("page", "Page-level fallback", "")
    parents = {}
    lines = []
    # PyMuPDF can put the identifier and the capitalized title on separate lines.
    text = re.sub(
        r"(?m)^([A-Z]{2}-\d+)\n(?=[A-Z][A-Z ]{3,})", r"\1 ", page["cleaned_text"]
    )
    for line in text.splitlines():
        match = HEADING.fullmatch(line)
        if match or line in bookmarks:
            if lines:
                yield record(page, current, lines)
            lines = []
            key, title = match.groups() if match else ("bookmark", line)
            current = (key, title, parents.get(key.rpartition(".")[0], ""))
            parents[key] = title
        lines.append(line)
    if lines:
        yield record(page, current, lines)


def record(page, current, lines):
    return {
        "document_id": page["document_id"],
        "page_start": page["pdf_page"],
        "page_end": page["pdf_page"],
        "section_id": current[0],
        "section_title": current[1],
        "parent_heading": current[2],
        "text": "\n".join(lines),
    }
