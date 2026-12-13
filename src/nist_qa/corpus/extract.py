import pandas as pd
import pymupdf as pdf
from transformers import AutoTokenizer

from ..config import PREPARATION, T1, C, P, check, preparation_stamp, save
from .chunk import chunks
from .clean import clean, margins
from .inventory import inventory
from .section_parser import sections
from .structured_controls import extract_controls


def prepare():
    docs = inventory()
    tok = AutoTokenizer.from_pretrained(
        C["embedding"]["model_name"], cache_dir=P["model_cache"], use_fast=True
    )
    tables = {"documents": docs, "pages": [], "sections": [], "chunks": []}
    seen = set()
    for d in docs:
        start = len(tables["pages"])
        with pdf.open(P["raw_data"] / d["local_filename"]) as doc:
            texts = [p.get_text(sort=True) for p in doc]
            repeated = margins(texts)
            toc = {t.strip() for _, t, *rest in doc.get_toc()}
            for n, (p, text) in enumerate(zip(doc, texts), 1):
                cleaned = clean(text, repeated)
                page = {
                    "document_id": d["document_id"],
                    "title": d["title"],
                    "revision": d["revision"],
                    "pdf_page": n,
                    "printed_label": p.get_label(),
                    "original_text": text,
                    "cleaned_text": cleaned,
                    "duplicate": cleaned in seen,
                    "empty": not cleaned,
                    "images": bool(p.get_images()),
                    "possible_table_or_diagram": bool(p.get_drawings() or "\t" in text),
                    "removed_margins": sorted(repeated.intersection(text.splitlines())),
                }
                seen.add(cleaned)
                parts = list(sections(page, toc))
                page["fallback"] = any(a["section_id"] == "page" for a in parts)
                page["sections"] = [a["section_id"] for a in parts]
                tables["pages"].append(page)
                tables["sections"].extend(parts)
                tables["chunks"].extend(chunks(parts, d, tok))
            check(
                any(c["document_id"] == d["document_id"] for c in tables["chunks"]),
                "Missing document text",
            )
            if d["document_id"] == "DOC05":
                controls = (tables["pages"][start:], d)
    for name, data in tables.items():
        save(P["processed_data"] / name / (name + ".jsonl"), data, True)
    df = pd.DataFrame(tables["chunks"])
    df.groupby("document_id").token_count.describe().to_csv(T1 / "chunk_statistics.csv")
    pd.DataFrame(tables["pages"]).drop(
        columns=["original_text", "cleaned_text"]
    ).to_csv(T1 / "preprocessing_quality.csv", index=False)
    save(
        T1 / "corpus_statistics.json",
        {k: len(v) for k, v in tables.items()}
        | {"duplicate_chunks": int(df.content_hash.duplicated().sum())},
    )
    extract_controls(*controls)
    save(PREPARATION, preparation_stamp(docs))
