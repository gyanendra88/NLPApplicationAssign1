from time import perf_counter

from ..config import C
from ..retrieval.context_builder import build_context
from ..schemas import QAResponse
from .direct_qa import complete
from .prompts import messages


def answer_rag(question, llm, retriever, question_id=None, top_k=5) -> QAResponse:
    r = QAResponse(question=question, question_id=question_id, system="rag")
    t = perf_counter()
    try:
        try:
            r.retrieved_chunks = retriever.search(question, top_k)
        finally:
            r.retrieval_ms = (perf_counter() - t) * 1000
            r.tool_calls = getattr(retriever, "calls", 1)
            r.query_embedding = getattr(retriever, "embedding", [])
        llm.load()
        left = (
            llm.limit
            - C["generation"]["max_new_tokens"]
            - llm.count(llm.render(messages(question, "")))
        )
        budget = min(C["retrieval"]["max_context_tokens"], left - 8)
        r.context, r.supplied, r.dropped = build_context(
            r.retrieved_chunks, llm.tokenizer, budget
        )
        r.context_tokens = llm.count(r.context)
        complete(
            r,
            llm,
            messages(question, r.context),
            corpus_ids(retriever),
        )
    except Exception as exc:  # noqa: BLE001 - preserve every failed inference row
        r.status, r.error = "ERROR", repr(exc)
    r.latency_ms = (perf_counter() - t) * 1000
    return r


def corpus_ids(retriever):
    from ..config import CH, rows

    chunks = getattr(retriever, "chunks", None)
    if chunks is None:
        chunks = rows(CH)
    return {c["chunk_id"] for c in chunks}
