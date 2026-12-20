"""Match saved upstream data to its actual verification history."""
import json
from ..config import T3, T4, check, rows, read
from ..schemas import QAResponse


def matched(records, questions):
    check(len(records)==len(questions)==20, "Missing or extra records")
    check(len({r["question_id"] for r in records})==20, "Duplicate ID")
    for r,q in zip(records,questions,strict=True):
        check(all(r[k]==q[k] for k in ("question_id","question")), "Question mismatch")
        QAResponse.model_validate(r)
    return records


def variants(folder, questions):
    for name in ("agent","planner_disabled"):
        source = matched(rows(T3/f"{name}_results.jsonl"),questions)
        traces = rows(T3/f"{name}_traces.jsonl")
        results = rows(folder/f"{name}.jsonl")
        verified = []
        for r,t,x in zip(source,traces,results,strict=True):
            check(x["history"][0]["response"]==QAResponse.model_validate(r).model_dump(),"Changed upstream")
            check(len(x["calls"])<=2 and len(x["history"])==len(x["calls"])+1,"Correction bound")
            check(t["question_id"]==r["question_id"],"Trace mismatch")
            r.update(cycles=t["cycles"],corrections=0,checks=0)
            final = x["final"]
            check(final["system"]==("agentic_verified" if name=="agent" else "agent_without_planner"),"Variant")
            final.update(cycles=t["cycles"],checks=len(x["history"]),corrections=len(x["calls"]),
                         extra_ms=x["extra_ms"],initial_status=r["status"],
                         retrieval_pool=[h for step in x["history"] for h in step["response"]["retrieved_chunks"]])
            verified.append(final)
        if name=="agent":
            yield source
        yield matched(verified,questions)


def ablate(system: str, questions: list[str], folder=None) -> list[QAResponse]:
    if folder is None:
        folder = max(p.parent for p in T4.glob("*/manifest.json"))
    from ..benchmark.freeze import frozen
    data,stamp=frozen()
    check(json.loads(read(folder/"manifest.json"))["benchmark"]==stamp,"Benchmark mismatch")
    check([q["question"] for q in data]==questions,"Frozen questions required")
    check(system in ("agent_without_planner","agent_without_verifier"),"Unknown ablation")
    return next([QAResponse.model_validate(x) for x in group] for group in variants(folder,data)
                if group[0]["system"]==system)
