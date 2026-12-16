import ast
import json
import os
from time import perf_counter

import pandas as pd
import torch

from ..benchmark.freeze import frozen
from ..config import ROOT, T2, C, check, digest, read, rows, save
from ..environment import environment
from ..generation.direct_qa import answer_direct
from ..generation.model import LocalLLM
from ..generation.rag_qa import answer_rag
from ..retrieval.hybrid import Search
from .metrics import metrics
from .retrieval_metrics import coverage

SYSTEMS = ["direct_llm", "rag"]


def reviewed_support(record, review, claims):
    """Require a human coverage audit and explicit supplied evidence per fact."""
    valid = {c["chunk_id"] for c in record["citations"] if c["valid"]}
    for claim in claims:
        if claim["verdict"] == "supported":
            ids = ast.literal_eval(claim["citations"] or "[]")
            check(isinstance(ids, list) and ids and set(ids) <= valid
                  and claim["text"].strip(), "Supported claim needs cited evidence")
    return (
        record["status"] == "OK"
        and review.get("claims_complete") == "yes"
        and bool(claims)
        and all(c["valid"] for c in record["citations"])
        and all(c["verdict"] == "supported" for c in claims)
    )


def run():
    data, stamp = frozen()
    folder = T2
    k = C["retrieval"]["final_top_k"]
    if os.getenv("NIST_SENSITIVITY") == "1":
        folder = T2 / "supplementary_k1"
        k = 1
    folder.mkdir(exist_ok=True, parents=True)
    llm = LocalLLM().load()
    start = perf_counter()
    engine = Search()
    setup = perf_counter() - start
    env = environment()
    fixed = {
        "config": C,
        "top_k": k,
        "benchmark": stamp,
        "environment": {
            k: v for k, v in env.items() if k not in ["free_disk", "available_ram"]
        },
        "threads": torch.get_num_threads(),
        "snapshots": {
            p.parents[1].name: read(p).strip()
            for p in sorted((ROOT / C["paths"]["model_cache"]).glob("models--*/refs/main"))
            if p.parents[1].name in {
                "models--" + C[k]["model_name"].replace("/", "--")
                for k in ("generation", "embedding")
            }
        },
        "revision": getattr(llm.model.config, "_commit_hash", None),
        "source": {
            str(p.relative_to(ROOT)): digest(p.read_bytes())
            for d, ext in [
                ("src", "*.py"),
                ("prompts", "*.txt"),
                ("artifacts/indexes", "index_metadata.json"),
            ]
            for p in (ROOT / d).rglob(ext)
        },
    }
    run_id = digest(fixed)
    path = folder / "run_manifest.json"
    if path.exists():
        check(
            json.loads(read(path))["run_id"] == run_id,
            "Archive previous run before changing settings",
        )
    else:
        check(not list(folder.glob("*results.jsonl")), "Missing run manifest")
        save(
            path,
            dict(
                **fixed,
                run_id=run_id,
                hardware=env,
                model_load_seconds=llm.load_seconds,
                index_load_seconds=setup,
            ),
        )
    results = []
    for system in SYSTEMS:
        dest = folder / (system + "_results.jsonl")
        previous = rows(dest) if dest.exists() else []
        check(len(previous) <= len(data), "Extra rows")
        for i, q in enumerate(data):
            question, key = q["question"], q["question_id"]
            if i < len(previous):
                x = previous[i]
                check(
                    (x["run_id"], x["question_id"], x["system"], x["question"])
                    == (run_id, key, system, question),
                    "Resume mismatch",
                )
            else:
                response = (
                    answer_direct(question, llm, key)
                    if system == "direct_llm"
                    else answer_rag(question, llm, engine, key, k)
                )
                x = q | response.model_dump() | {"run_id": run_id}
                previous.append(x)
                save(dest, previous, True)
            results.append(x)
            print(system, key, x["status"], x["error"][:150])
    report(results, folder)


def report(results, folder):
    common = "run_id question_id system status error "
    for name, fields in [
        (
            "retrieval",
            "retrieved_chunks supplied dropped query_embedding retrieval_ms tool_calls",
        ),
        (
            "generation",
            "raw_model_output input_tokens output_tokens generation_ms latency_ms",
        ),
        ("prompt", "prompt context context_tokens"),
    ]:
        save(
            folder / (name + "_traces.jsonl"),
            [
                {k: x[k] for k in (common + fields).split()}
                for x in results
                if name != "retrieval" or x["system"] == "rag"
            ],
            True,
        )
    keys = ["run_id", "system", "question_id"]

    def template(name, items, fields):
        path = folder / (name + "_review_template.csv")
        if not path.exists():
            pd.DataFrame(items, columns=fields).to_csv(path, index=False)
        return pd.read_csv(path, dtype=str, keep_default_na=False).to_dict("records")

    answers = template(
        "answer",
        results,
        keys
        + [
            "question",
            "expected_behavior",
            "behavior",
            "answer",
            "gold_answer",
            "required_answer_elements",
            "supporting_evidence",
            "score",
            "all_hops",
            "claims_complete",
            "failure_category",
            "incorrect_evidence",
            "root_cause",
            "improvement",
        ],
    )
    claims = template(
        "claim",
        [x | c for x in results for c in x["claims"]],
        keys + ["text", "citations", "verdict"],
    )

    def key(x):
        return tuple(x[k] for k in keys)

    by_id = {key(x): x for x in answers}
    check(
        len(by_id) == len(answers) == len(results)
        and all(key(c) in by_id for c in claims),
        "Review keys changed",
    )
    failures = []
    comparison = {}
    for x in results:
        review = by_id[key(x)]
        score = float(review["score"]) if review["score"] else None
        if x["status"] != "OK":
            score = 0
        check(score in (None, 0, 0.5, 1), "Invalid review score")
        if score == 1:
            check(x["expected_behavior"] == x["behavior"], "Check behavior score")
            if x["category"] == "multi_hop":
                check(review["all_hops"] == "yes", "Check hops")
        x.update(score=score, all_hops=review["all_hops"])
        system = x["system"]
        row = comparison.setdefault(
            x["question_id"],
            {
                k: x[k]
                for k in [
                    "question_id",
                    "question",
                    "category",
                    "expected_behavior",
                    "gold_answer",
                ]
            },
        )
        row.update(
            {
                system + "_" + k: x[k]
                for k in ["answer", "behavior", "score", "latency_ms", "status"]
            }
        )
        if system == "rag":
            hits = x["retrieved_chunks"]
            context = [h for h in hits if h["chunk_id"] in x["supplied"]]
            x.update(
                coverage(x, hits),
                context_coverage=coverage(x, context).get("group_coverage"),
            )
            reviewed = [c for c in claims if key(c) == key(x)]
            support = reviewed_support(x, review, reviewed)
            row["evidence_supported"] = support
            row["claims_complete"] = review.get("claims_complete", "")
            row.update(
                cited_documents=sorted(
                    {c["evidence"]["document_id"] for c in x["citations"] if c["valid"]}
                ),
                support="support_reviewed" if support else x["confidence"]["method"],
                error_classification=review["failure_category"],
            )
            if (
                score in (0, 0.5)
                or review["failure_category"]
                or any(not c["valid"] for c in x["citations"])
            ):
                stage = (
                    "output"
                    if x["status"] != "OK"
                    else "retrieval"
                    if x.get("group_coverage", 1) < 1
                    else "context"
                    if x.get("context_coverage") is not None and x["context_coverage"] < 1
                    else "attribution"
                    if any(not c["valid"] for c in x["citations"])
                    else "generation"
                )
                failures.append(
                    x
                    | {
                        "candidate_stage": stage,
                        "missing_evidence": [
                            e
                            for e in x["supporting_evidence"]
                            if not set(e["chunk_ids"]).intersection(x["supplied"])
                        ],
                        "review": review,
                    }
                )
    save(folder / "rag_failure_analysis.jsonl", failures, True)
    pd.DataFrame(comparison.values()).to_csv(
        folder / "baseline_comparison.csv", index=False
    )
    stats = []
    for system in SYSTEMS:
        for cat in ["all"] + sorted({x["category"] for x in results}):
            subset = [
                x
                for x in results
                if x["system"] == system and cat in ("all", x["category"])
            ]
            stats.append(
                dict(
                    system=system,
                    category=cat,
                    **metrics(
                        subset,
                        [c for c in claims if key(c) in {key(x) for x in subset}],
                    ),
                )
            )
    summary = [s for s in stats if s["category"] == "all"]
    save(folder / "metrics_summary.json", summary)
    print(summary, "Failure candidates", len(failures))
    cats = pd.DataFrame([s for s in stats if s["category"] != "all"])
    cats.to_csv(folder / "category_metrics.csv", index=False)
    figures = folder / "figures"
    figures.mkdir(exist_ok=True)
    frame = pd.DataFrame(summary).set_index("system")
    for name, df in [
        ("accuracy", frame[["strict", "graded"]]),
        ("categories", cats.pivot(index="category", columns="system", values="strict")),
        ("fallback", frame[["fallback"]]),
        ("hops", frame[["multi_hop"]]),
        ("latency", frame[["median_ms"]]),
        ("evidence", frame[["citation_validity", "grounding"]]),
    ]:
        if name not in ["latency", "evidence"] and frame.pending.sum():
            continue
        values = df.dropna(axis=1, how="all").dropna(how="all")
        if not values.empty:
            values.astype(float).plot.bar(title=name, rot=20).figure.savefig(
                figures / (name + ".png"), bbox_inches="tight"
            )
