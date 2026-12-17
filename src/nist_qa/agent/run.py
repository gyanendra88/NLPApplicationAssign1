"""Task 3 Lab run: planned agent and planner-disabled ablation on the frozen 20 questions.

Only question text goes into the agent. Gold data is not read here;
scoring against gold belongs to Task 5.
"""
import csv
import json
from time import perf_counter

import torch

from ..benchmark.freeze import frozen
from ..config import ROOT, C, P, check, digest, read, rows, save
from ..environment import environment
from ..generation.model import LocalLLM
from .agent_loop import AgenticQA
from .tools import Toolbox

T3 = P["outputs"] / "task3"
VARIANTS = {"agent": True, "planner_disabled": False}


def identity():
    env = environment()
    fixed = {
        "config": C,
        "threads": torch.get_num_threads(),
        "environment": {k: v for k, v in env.items() if k not in ["free_disk", "available_ram"]},
        "source": {
            str(p.relative_to(ROOT)): digest(p.read_bytes())
            for d, ext in [("src", "*.py"), ("prompts", "*.txt"), ("artifacts/indexes", "index_metadata.json")]
            for p in sorted((ROOT / d).rglob(ext))
        },
    }
    return fixed, env


def run(variants=VARIANTS):
    data, stamp = frozen()
    T3.mkdir(parents=True, exist_ok=True)
    llm = LocalLLM().load()
    t = perf_counter()
    tools = Toolbox()
    tool_load = perf_counter() - t
    fixed, env = identity()
    fixed["benchmark"] = stamp
    run_id = digest(fixed)
    path = T3 / "run_manifest.json"
    if path.exists():
        check(json.loads(read(path))["run_id"] == run_id, "Archive previous Task 3 run before changing code or settings")
    else:
        save(path, dict(**fixed, run_id=run_id, hardware=env,
                        model_load_seconds=llm.load_seconds, tool_load_seconds=tool_load))
    for name, planned in variants.items():
        agent = AgenticQA(llm, tools, use_planner=planned)
        dest, tdest = T3 / f"{name}_results.jsonl", T3 / f"{name}_traces.jsonl"
        done = rows(dest) if dest.exists() else []
        traces = rows(tdest) if tdest.exists() else []
        check(len(done) == len(traces) <= len(data), "Results and traces out of step")
        for i, q in enumerate(data):
            if i < len(done):
                check((done[i]["run_id"], done[i]["question_id"]) == (run_id, q["question_id"]), "Resume mismatch")
                continue
            # question text only; the id is kept for logging
            response = agent.answer(q["question"], q["question_id"])
            done.append(response.model_dump() | {"run_id": run_id})
            traces.append(agent.trace | {"run_id": run_id})
            save(dest, done, True)
            save(tdest, traces, True)
            print(name, q["question_id"], agent.trace["classification"], "|",
                  agent.trace["stop_reason"], "|", response.behavior, response.status,
                  f"{response.latency_ms:.0f} ms", response.tool_calls, "calls")
        summarize(name, traces, done)
    return run_id


def summarize(name, traces, results):
    out = T3 / f"{name}_summary.csv"
    with out.open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["question_id", "classification", "plan_steps", "cycles", "backend_calls",
                    "tools", "documents_found", "stop_reason", "behavior", "status",
                    "valid_citations", "cited", "latency_ms", "retrieval_ms", "generation_ms"])
        for t, r in zip(traces, results):
            w.writerow([t["question_id"], t["classification"], len(t["plan"]), t["cycles"],
                        t["backend_calls"], " ".join(c["tool"] for c in t["calls"]),
                        " ".join(t["documents_found"]), t["stop_reason"], r["behavior"], r["status"],
                        sum(c["valid"] for c in r["citations"]), len(r["citations"]),
                        round(r["latency_ms"], 1), round(r["retrieval_ms"], 1),
                        None if r["generation_ms"] is None else round(r["generation_ms"], 1)])
