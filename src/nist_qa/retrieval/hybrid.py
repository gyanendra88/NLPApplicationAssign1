from ..config import C, check
from .dense import load_dense_index
from .sparse import load_sparse_index

R = C["retrieval"]


def fuse(sparse, dense, top_k, k=60):
    fused = {}
    for name, hits in [("sparse", sparse), ("dense", dense)]:
        for h in hits:
            x = fused.setdefault(
                h.chunk_id,
                h.model_copy(update={"score": 0.0, "retrieval_method": "hybrid"}),
            )
            if getattr(x, name + "_rank") is not None:
                continue
            setattr(x, name + "_rank", h.rank)
            setattr(x, "bm25_score" if name == "sparse" else "dense_score", h.score)
            x.score += 1 / (k + h.rank)
    result = sorted(fused.values(), key=lambda x: (-x.score, x.chunk_id))[:top_k]
    for i, x in enumerate(result, 1):
        x.rank = i
    return result


class Search:
    def __init__(self, strategy=R["strategy"]):
        check(strategy in ("sparse", "dense", "hybrid"), "Unknown strategy")
        self.strategy = strategy
        self.s = load_sparse_index() if strategy != "dense" else None
        self.d = load_dense_index() if strategy != "sparse" else None
        self.chunks = (self.s or self.d).chunks

    def search(self, query, top_k=5, filters=None):
        self.calls = 0
        self.embedding = []
        if self.s:
            self.calls += 1
            a = self.s.search(query, max(top_k, R["sparse_top_k"]), filters)
            if not self.d:
                return a[:top_k]
        if self.d:
            self.calls += 1
            b = self.d.search(query, max(top_k, R["dense_top_k"]), filters)
            self.embedding = self.d.vector[0].tolist()
            if not self.s:
                return b[:top_k]
        return fuse(a, b, top_k, R["rrf_k"])
