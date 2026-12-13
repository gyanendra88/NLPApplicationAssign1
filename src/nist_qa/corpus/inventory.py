import pandas as pd
import pymupdf as pdf

from ..config import MAN, P, check, config, digest
from ..schemas import DocumentRecord


def inspect_pdf(path):
    b = path.read_bytes()
    check(b.startswith(b"%PDF-"), "Invalid PDF signature")
    with pdf.open(stream=b, filetype="pdf") as doc:
        check(doc.page_count and not doc.needs_pass, "Unreadable PDF")
        return {"file_size_bytes": len(b), "sha256": digest(b), "page_count": len(doc)}


def inventory():
    data = pd.read_csv(MAN, dtype=str, keep_default_na=False).to_dict("records")
    expected = config("corpus_sources")
    check(
        [d["document_id"] for d in data] == [f"DOC0{i}" for i in range(1, 9)]
        and len(expected) == 8,
        "Need all eight",
    )
    for d, s in zip(data, expected):
        DocumentRecord.model_validate(d)
        check(
            all(str(v) == d[k] for k, v in s.items() if k != "alternate_url"),
            "Metadata changed",
        )
        check(
            inspect_pdf(P["raw_data"] / d["local_filename"])["sha256"] == d["sha256"],
            "PDF changed",
        )
    return data
