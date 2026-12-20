"""Validate completed baseline traces against the frozen questions and chunks."""
import json
from nist_qa.benchmark.freeze import frozen
from nist_qa.config import CH, check, guard, read, rows
from nist_qa.generation.prompts import messages


def audit():
    from nist_qa.config import T2
    if not (T2 / "direct_llm_results.jsonl").exists():
        T2 = T2 / "privaterecords"
    guard()
    questions, stamp = frozen()
    manifest = json.loads(read(T2 / "run_manifest.json"))
    check(stamp == manifest["benchmark"], "Benchmark changed")
    chunks = {h["chunk_id"]: h for h in rows(CH)}
    records = []
    for system in ("direct_llm", "rag"):
        data = rows(T2 / f"{system}_results.jsonl")
        for q, r in zip(questions, data, strict=True):
            label = f"{system} {q['question_id']}"
            check(r["run_id"] == manifest["run_id"] and r["system"] == system
                  and r["question_id"] == q["question_id"] and r["question"] == q["question"], label)
            check(r["raw_model_output"] and r["latency_ms"] > 0 and r["generation_ms"] > 0
                  and r["input_tokens"] > 0 and r["output_tokens"] > 0, label)
            rag = system == "rag"
            check(r["tool_calls"] == (2 if rag else 0), label)
            check(len(r["query_embedding"]) == (384 if rag else 0), label)
            check(len(r["retrieved_chunks"]) == (manifest["top_k"] if rag else 0), label)
            for h in r["retrieved_chunks"]:
                check(chunks[h["chunk_id"]]["text"] == h["text"], label)
                if h["chunk_id"] in r["supplied"]:
                    check(h["text"] in r["context"], label)
            check(bool(r["context"]) == rag and bool(r["supplied"]) == rag, label)
            for c in r["citations"]:
                check(c["valid"] == (c["chunk_id"] in r["supplied"] and c["chunk_id"] in chunks), label)
            turns = messages(q["question"], r["context"] if rag else None)
            expected = "".join(f"<|im_start|>{t['role']}\n{t['content']}<|im_end|>\n" for t in turns)
            check(r["prompt"] == expected + "<|im_start|>assistant\n", label + " prompt")
        records.extend(data)
        print(system, len(data), "responses,", sum(x["status"] == "OK" for x in data), "parsed")
    for name in ("prompt", "generation", "retrieval"):
        traces = rows(T2 / f"{name}_traces.jsonl")
        subset = [r for r in records if name != "retrieval" or r["system"] == "rag"]
        for trace, r in zip(traces, subset, strict=True):
            check(all(r[k] == v for k, v in trace.items()), name + " trace mismatch")
        print(name, len(traces), "matched")
    print("Verified", manifest["run_id"])


if __name__ == "__main__":
    audit()
