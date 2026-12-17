"""The three evidence tools the agent can call.

Each tool wraps an existing Task 1/2 backend, so nothing here builds or
changes an index. Every call returns its hits plus the raw facts needed
for a ToolCallTrace (inputs, outputs, ids, timing).
"""
from time import perf_counter

from ..schemas import RetrievalResult

TOOLS = ("sparse_search", "dense_search", "control_lookup")


class Toolbox:
    def __init__(self, sparse=None, dense=None, lookup=None):
        # backends can be injected for tests; otherwise load the frozen ones
        if sparse is None or dense is None or lookup is None:
            from ..retrieval.hybrid import Search
            from ..retrieval.structured import ControlLookup

            sparse = sparse or Search("sparse")
            dense = dense or Search("dense")
            lookup = lookup or ControlLookup()
        self.backends = {
            "sparse_search": sparse,
            "dense_search": dense,
            "control_lookup": lookup,
        }
        self.chunks = getattr(sparse, "chunks", None)

    def call(self, tool, query, document_id=None, top_k=5):
        """Run one tool. Returns (hits, record) and never raises."""
        filters = {"document_id": document_id} if document_id else None
        t = perf_counter()
        error = ""
        hits = []
        try:
            if tool == "control_lookup":
                chunks = self.backends[tool].lookup(query)
                hits = [
                    RetrievalResult(
                        **c.model_dump(),
                        rank=i,
                        score=1.0,
                        retrieval_method="control_lookup",
                    )
                    for i, c in enumerate(chunks[:top_k], 1)
                ]
            else:
                hits = self.backends[tool].search(query, top_k, filters)
        except Exception as exc:  # noqa: BLE001 - a failed tool is a trace, not a crash
            error = repr(exc)
        record = {
            "tool": tool,
            "inputs": {"query": query, "filters": filters, "top_k": top_k},
            "outputs": {
                "hits": [
                    {
                        "chunk_id": h.chunk_id,
                        "document_id": h.document_id,
                        "section": f"{h.section_id} {h.section_title}".strip(),
                        "pages": f"{h.page_start}-{h.page_end}",
                        "score": round(h.score, 4),
                    }
                    for h in hits
                ],
                "error": error,
            },
            "evidence_ids": [h.chunk_id for h in hits],
            "elapsed_ms": (perf_counter() - t) * 1000,
        }
        return hits, record
