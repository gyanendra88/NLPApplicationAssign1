"""Read-only Lab preflight and optional non-benchmark inference."""
import sys

from nist_qa.config import C, check, guard
from nist_qa.benchmark.freeze import frozen
from nist_qa.generation.direct_qa import answer_direct
from nist_qa.generation.model import LocalLLM
from nist_qa.generation.rag_qa import answer_rag
from nist_qa.retrieval.hybrid import Search
from nist_qa.retrieval.structured import lookup_control


def main():
    guard()
    data, stamp = frozen()
    engine = Search("hybrid")
    hits = engine.search("AC-2 account management")
    check(len(hits) == 5 and len(lookup_control("AC-2")) == 1, "Lookup mismatch")
    llm = LocalLLM().load()
    print("Task 2 | Remote Lab | Python", sys.version.split()[0])
    print(stamp["status"], stamp["version"], len(data), "questions")
    print("Benchmark", stamp["benchmark"])
    print("Corpus   ", stamp["corpus"])
    print(len(engine.chunks), "chunks | AC-2 rows 1 | hybrid", [h.chunk_id for h in hits])
    print("Encoder", C["embedding"]["model_name"])
    print("Generator", C["generation"]["model_name"], llm.model.device, llm.model.dtype)
    print("Model loaded in", round(llm.load_seconds, 2), "s | capacity", llm.limit)
    print("Generation", C["generation"])
    if "--smoke" in sys.argv:
        question = "What does the acronym CSF stand for in NIST publications?"
        check(all(q["question"] != question for q in data), "Use a separate smoke test")
        print("Smoke test only", question)
        for r in (answer_direct(question, llm), answer_rag(question, llm, engine)):
            print(r.system, r.status, r.error, r.raw_model_output)


if __name__ == "__main__":
    main()
