from statistics import mean, median

from ..config import check


def ratio(a, b):
    return a / b if b else None


def metrics(records, claims):
    n = len(records)
    ready = [x for x in records if x["score"] is not None]

    def group(name):
        return [x for x in records if name in (x["category"], x["expected_behavior"])]

    def rate(items, hops=False):
        return (
            ratio(
                sum(
                    x["score"] == 1
                    and x["behavior"] == x["expected_behavior"]
                    and (not hops or x["all_hops"] == "yes")
                    for x in items
                ),
                len(items),
            )
            if all(x["score"] is not None for x in items)
            else None
        )

    def avg(k):
        vals = [x[k] for x in records if x.get(k) is not None]
        return mean(vals) if vals else None

    labels = [x["verdict"] for x in claims if x["verdict"]]
    check(
        all(x in ("supported", "contradicted", "not_established") for x in labels),
        "Invalid verdict",
    )
    rag = records[0]["system"] != "direct_llm"
    citations = [c for x in records for c in x["citations"]]
    valid = sum(c["valid"] for c in citations)
    answerable = group("answer")
    return dict(
        n=n,
        pending=n - len(ready),
        strict=ratio(sum(x["score"] == 1 for x in ready), n)
        if len(ready) == n
        else None,
        graded=avg("score") if len(ready) == n else None,
        fallback=rate(group("clarify") + group("abstain")),
        clarification=rate(group("clarify")),
        abstention=rate(group("abstain")),
        multi_hop=rate(group("multi_hop"), True),
        multi_n=len(group("multi_hop")),
        fallback_n=len(group("clarify") + group("abstain")),
        over_abstention=ratio(
            sum(x["behavior"] == "abstain" for x in answerable), len(answerable)
        ),
        claims=len(claims),
        assessed=len(labels),
        supported=labels.count("supported"),
        contradicted=labels.count("contradicted"),
        not_established=labels.count("not_established"),
        unsupported=len(labels) - labels.count("supported"),
        assessment_coverage=ratio(len(labels), len(claims)),
        grounding=ratio(labels.count("supported"), len(labels)) if rag else None,
        citations=len(citations),
        citation_validity=ratio(valid, len(citations)) if rag else None,
        invalid_rate=ratio(len(citations) - valid, len(citations)) if rag else None,
        median_ms=median(x["latency_ms"] for x in records),
        mean_ms=avg("latency_ms"),
        retrieval_ms=avg("retrieval_ms"),
        generation_ms=avg("generation_ms"),
        tool_calls=avg("tool_calls"),
        parse_failure_rate=sum(x["status"] == "PARSE_ERROR" for x in records) / n,
        errors=sum(x["status"] != "OK" for x in records),
        context_tokens=avg("context_tokens"),
        generated_tokens=avg("output_tokens"),
        **{
            k: avg(k)
            for k in [
                "document_recall",
                "chunk_recall",
                "group_coverage",
                "context_coverage",
            ]
        },
    )
