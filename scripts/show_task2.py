"""Display a saved Lab execution trace without starting another writer."""
import argparse
import json
from textwrap import fill

from nist_qa.config import T2, check, guard, read, rows


def show(system, question_id, prompt=False):
    guard()
    manifest = json.loads(read(T2 / "run_manifest.json"))
    data = rows(T2 / f"{system}_results.jsonl")
    record = next(x for x in data if x["question_id"] == question_id)
    check(record["run_id"] == manifest["run_id"], "Different run")
    print("Task 2 | Saved Lab trace |", system, question_id, manifest["run_id"][:16])
    print(manifest["config"]["generation"]["model_name"], record["status"])
    print(fill(record["question"], 92))
    print("Tool calls", record["tool_calls"], "| context tokens", record["context_tokens"],
          "| latency (ms)", round(record["latency_ms"]))
    if prompt:
        print(record["prompt"])
        return
    if system == "rag":
        print("Query dimensions", len(record["query_embedding"]))
        print("Rank  Chunk                BM25      Dense     RRF       Supplied")
        for h in record["retrieved_chunks"]:
            scores = [f"{h[k]:9.5f}" if h[k] is not None else "        -" for k in
                      ("bm25_score", "dense_score", "score")]
            print(f'{h["rank"]:4}  {h["chunk_id"]:18}', *scores,
                  h["chunk_id"] in record["supplied"])
        print("Cited IDs and validity", [(c["chunk_id"], c["valid"]) for c in record["citations"]])
    print(record["confidence"]["method"], "|", record["support_status"])
    print("Raw model output")
    print(record["raw_model_output"])
    if record["error"]:
        print(record["error"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("system", choices=["direct_llm", "rag"])
    parser.add_argument("question_id")
    parser.add_argument("--prompt", action="store_true")
    args = parser.parse_args()
    show(args.system, args.question_id, args.prompt)
