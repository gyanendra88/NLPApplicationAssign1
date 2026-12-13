from time import perf_counter

from ..schemas import QAResponse
from .prompts import messages
from .response_parser import attribute


def complete(r, llm, msg, corpus=None):
    r.prompt = llm.render(msg)
    trace = llm.generate(msg)
    for key, value in trace.model_dump().items():
        setattr(r, key, value)
    attribute(r, corpus)


def answer_direct(question, llm, question_id=None) -> QAResponse:
    r = QAResponse(question=question, question_id=question_id, system="direct_llm")
    t = perf_counter()
    try:
        llm.load()
        complete(r, llm, messages(question))
    except Exception as exc:  # noqa: BLE001 - preserve every failed inference row
        r.status, r.error = "ERROR", repr(exc)
    r.latency_ms = (perf_counter() - t) * 1000
    return r
