"""Replay a saved answer and spend at most two additional retrieval attempts."""
from time import perf_counter

from ..config import check
from ..schemas import QAResponse
from ..agent.agent_loop import AgenticQA
from ..agent.router import publications
from .injection_detection import detect
from .verifier import assess


def correct(response: QAResponse, attempt: int, agent=None, log=None) -> QAResponse:
    check(attempt in (1, 2), "Correction limit")
    if agent is None:
        from ..generation.model import LocalLLM
        from ..agent.tools import Toolbox
        agent = AgenticQA(LocalLLM(), Toolbox())
    r = QAResponse(question=response.question, question_id=response.question_id, system=response.system)
    query = r.question + " " + " ".join(response.answer.split()[:12])
    docs, _ = publications(r.question)
    tool = "sparse_search" if attempt == 1 else "dense_search"
    hits, record = agent.tools.call(tool, query, docs[0] if len(docs)==1 else None, 5)
    if log is not None:
        log.append(record)
    check(not record["outputs"]["error"], str(record))
    hits = [h for h in hits if not detect(h.text)]
    r.tool_calls, r.retrieval_ms = 1, record["elapsed_ms"]
    if hits:
        instruction = " Quote complete supporting sentences exactly with their Chunk IDs. If incomplete, abstain."
        agent.generate(r, r.question + instruction, hits)
    else:
        r.status, r.behavior, r.answer = "OK", "abstain", "No usable evidence was retrieved."
    return r


def verify(original, agent):
    start = perf_counter()
    current = original
    history, calls = [], []
    while True:
        audit = assess(current)
        history.append(dict(response=current.model_dump(), audit=audit))
        if current.status == "OK" and current.behavior in ("clarify", "abstain"):
            stop = current.behavior
            break
        if audit["accepted"]:
            stop = "verified"
            break
        if len(calls) == 2:
            stop = "insufficient evidence after two attempts"
            current = QAResponse(question=original.question, question_id=original.question_id,
                system=original.system, status="OK", behavior="abstain",
                answer="I cannot establish a complete answer from the supplied evidence.")
            break
        current = correct(current, len(calls)+1, agent, calls)
    final = current.model_copy(deep=True)
    final.system = "agentic_verified" if agent.use_planner else "agent_without_planner"
    final.evidence_supported = stop == "verified"
    if final.evidence_supported:
        final.support_status = "supported"
    extra_ms = (perf_counter()-start)*1000
    final.latency_ms = original.latency_ms + extra_ms
    final.tool_calls = original.tool_calls + len(calls)
    for key in ("input_tokens","output_tokens","generation_ms","retrieval_ms"):
        vals = [h["response"][key] for h in history if h["response"][key] is not None]
        setattr(final,key,sum(vals) if vals else None)
    return dict(final=final.model_dump(), history=history, calls=calls, stop=stop, extra_ms=extra_ms)
