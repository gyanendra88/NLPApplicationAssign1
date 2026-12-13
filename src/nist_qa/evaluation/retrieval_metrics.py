from time import perf_counter

import pandas as pd

from ..benchmark.freeze import frozen
from ..config import T1, save
from ..retrieval.hybrid import Search


def coverage(q, hits):
    groups = [set(e["chunk_ids"]) for e in q["supporting_evidence"]]
    if not groups:
        return {}
    gold = set.union(*groups)
    docs = set(q["supporting_document_ids"])
    ids = [x["chunk_id"] for x in hits]
    matched = [bool(g.intersection(ids)) for g in groups]
    return {
        "hit": int(any(matched)),
        "document_recall": len(docs.intersection(x["document_id"] for x in hits))
        / len(docs),
        "chunk_recall": len(gold.intersection(ids)) / len(gold),
        "mrr": next((1 / i for i, x in enumerate(ids, 1) if x in gold), 0),
        "group_coverage": sum(matched) / len(groups),
        "all_groups": int(all(matched)),
        "multi_all": int(all(matched)) if q["category"] == "multi_hop" else None,
    }


def run():
    data, manifest = frozen()
    engine = Search("hybrid")
    scores = []
    traces = []
    for q in data:
        for method, backend in [
            ("sparse", engine.s),
            ("dense", engine.d),
            ("hybrid", engine),
        ]:
            start = perf_counter()
            hits = backend.search(q["question"], 10)
            ms = (perf_counter() - start) * 1000
            hits = [h.model_dump() for h in hits]
            traces.append(
                {
                    "question_id": q["question_id"],
                    "method": method,
                    "hits": hits,
                    "latency_ms": ms,
                    "manifest": manifest,
                }
            )
            for k in (1, 3, 5, 10):
                metrics = coverage(q, hits[:k])
                if metrics:
                    scores.append(
                        dict(
                            category=q["category"],
                            method=method,
                            k=k,
                            latency_ms=ms,
                            **metrics,
                        )
                    )
    save(T1 / "retrieval_results.jsonl", traces, True)
    frame = pd.DataFrame(scores)
    for extra, file in [
        ([], "retrieval_metrics"),
        (["category"], "retrieval_category_comparison"),
    ]:
        grouped = frame.groupby(["method", "k"] + extra)
        summary = grouped.mean(numeric_only=True)
        summary["n"] = grouped.size()
        summary["multi_n"] = grouped.multi_all.count()
        summary.to_csv(T1 / (file + ".csv"))
    (T1 / "figures").mkdir(exist_ok=True)
    frame.groupby(["k", "method"]).group_coverage.mean().unstack().plot.bar(
        ylabel="Evidence group coverage"
    ).figure.savefig(T1 / "figures/coverage.png", bbox_inches="tight")
