"""Evidence-only repairs. Preserve every rejected candidate and original generation."""
from time import perf_counter
from ..schemas import QAResponse, EvidenceCitation, Claim
from ..agent.revised import suspicious
from ..retrieval.context_builder import build_context
from .requirements import audit,catalog


def compose(original,pool,tokenizer):
    groups=catalog(original.question,pool)
    if not groups:
        return None
    group=groups[0]
    h=next(x for x in pool if x.chunk_id==group["id"])
    candidate=QAResponse(question=original.question,question_id=original.question_id,system=original.system,
        behavior="answer",status="OK",retrieved_chunks=[h],answer="; ".join(group["parts"]),
        citations=[EvidenceCitation(chunk_id=h.chunk_id,exists=True,valid=True,evidence=h)],
        claims=[Claim(text=item,citations=[h.chunk_id]) for item in group["parts"]])
    candidate.context,candidate.supplied,candidate.dropped=build_context([h],tokenizer,3000)
    candidate.context_tokens=len(tokenizer.encode(candidate.context,add_special_tokens=False))
    return candidate


def repair(r,tools,tokenizer):
    start=perf_counter()
    current=r
    pool={h.chunk_id:h for h in r.retrieved_chunks if h.chunk_id in r.supplied and h.text in r.context and not suspicious(h.text)}
    history,calls=[],[]
    verify_ms=0
    for attempt in range(3):
        t=perf_counter()
        report=audit(current)
        verify_ms+=(perf_counter()-t)*1000
        history.append(dict(response=current.model_dump(),audit=report))
        if current.status=="OK" and current.behavior in ("clarify","abstain") and report["appropriate_form"]:
            stop="retained "+current.behavior
            break
        if report["accepted"]:
            stop="accepted revision" if attempt else "accepted initial"
            break
        if attempt==2:
            stop="insufficient support after two probes"
            current=QAResponse(question=r.question,question_id=r.question_id,system=r.system,status="OK",
                behavior="abstain",answer="I cannot establish a complete answer from the available publications.")
            break
        req=report["requirements"]
        targets=report["missing_sources"] or req["sources"]
        doc=targets[attempt%len(targets)] if targets else None
        facet=req["aspects"][attempt%len(req["aspects"])]
        focus=req["kind"] or ("comparison" if req["comparison"] else "definition")
        query=facet+" "+focus+(" list of" if req["kind"] else " guidance")
        tool="sparse_search" if attempt==0 else "dense_search"
        tick=perf_counter()
        hits,record=tools.call(tool,query,doc,5)
        if record["outputs"]["error"]:
            raise RuntimeError(record["outputs"]["error"])
        pool.update({h.chunk_id:h for h in hits})
        proposed=compose(r,list(pool.values()),tokenizer)
        if proposed is not None:
            current=proposed
        record.update(attempt=attempt+1,defects=report["defects"],pool=list(pool),
                      action="compose cited list" if proposed else "no defensible extract, retain for recheck",
                      correction_ms=(perf_counter()-tick)*1000)
        calls.append(record)
    final=current.model_copy(deep=True)
    final.system="agentic_verified" if r.system=="agent_without_verifier" else "agent_without_planner"
    final.evidence_supported=report["accepted"]
    final.support_status="supported" if final.evidence_supported else "not_established"
    if final.evidence_supported:
        final.confidence=dict(method="statement and coverage checks",value=None,interpretation="Heuristic only")
    final.tool_calls=r.tool_calls+len(calls)
    final.retrieval_ms=r.retrieval_ms+sum(c["elapsed_ms"] for c in calls)
    final.input_tokens,final.output_tokens,final.generation_ms=r.input_tokens,r.output_tokens,r.generation_ms
    extra=(perf_counter()-start)*1000
    final.latency_ms=r.latency_ms+extra
    return dict(final=final.model_dump(),history=history,calls=calls,stop=stop,extra_ms=extra,
                verification_ms=verify_ms,correction_ms=sum(c["correction_ms"] for c in calls),
                final_audit=audit(final),review="pending")
