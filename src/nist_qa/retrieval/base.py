import json
from typing import Protocol

from ..config import CH, PREPARATION, C, check, digest, preparation_stamp, read, rows
from ..schemas import EvidenceChunk, GenerationTrace, QAResponse, RetrievalResult


class Retriever(Protocol):
    def search(
        self, query: str, top_k: int = 5, filters: dict | None = None
    ) -> list[RetrievalResult]: ...


class StructuredLookup(Protocol):
    def lookup(self, control_id: str) -> list[EvidenceChunk]: ...


class Generator(Protocol):
    def generate(
        self, messages: list[dict], max_new_tokens: int | None = None
    ) -> GenerationTrace: ...


class QASystem(Protocol):
    def answer(self, question: str, question_id: str | None = None) -> QAResponse: ...


def fingerprint():
    from ..corpus.inventory import inventory

    stamp = preparation_stamp(inventory())
    check(
        json.loads(read(PREPARATION)) == stamp,
        "Stale chunks. Run prepare_corpus before indexing.",
    )
    return digest(stamp)


def metadata(chunks):
    check(chunks == rows(CH), "Only index complete clean chunks")
    return {
        "corpus": fingerprint(),
        "configuration": C["chunking"],
        "model": C["embedding"]["model_name"],
        "count": len(chunks),
    }


def validate(path):
    meta = json.loads(read(path / "index_metadata.json"))
    check(meta["corpus"] == fingerprint(), "Stale index")
    return meta


def ranked(chunks, pairs, method, k, filters):
    out = []
    for idx, score in pairs:
        c = chunks[int(idx)]
        if all(
            c[{"revision": "document_revision", "status": "document_status"}.get(a, a)]
            == b
            for a, b in (filters or {}).items()
        ):
            out.append(
                RetrievalResult(
                    **c, rank=len(out) + 1, score=float(score), retrieval_method=method
                )
            )
            if len(out) >= k:
                break
    return out
