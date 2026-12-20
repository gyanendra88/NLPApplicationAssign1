"""Generate new verification records in an exclusive directory."""
import json
import subprocess
from datetime import datetime, timezone

from nist_qa.agent.agent_loop import AgenticQA
from nist_qa.agent.tools import Toolbox
from nist_qa.benchmark.freeze import frozen
from nist_qa.config import C, ROOT, T2, T3, T4, CH, P, guard, check, digest, rows, read, save
from nist_qa.environment import environment
from nist_qa.generation.model import LocalLLM
from nist_qa.schemas import QAResponse
from nist_qa.verification.correction import verify
from nist_qa.verification.stress import stress, CASES


def run():
    guard()
    questions, stamp = frozen()
    a = json.loads(read(T3/"run_manifest.json"))
    b = json.loads(read(T2/"privaterecords/run_manifest.json"))
    check(a["benchmark"] == b["benchmark"] == stamp, "Benchmark mismatch")
    for k in ("generation","retrieval","embedding"):
        check(a["config"][k] == b["config"][k] == C[k], k)
    for name, revision in b["snapshots"].items():
        check(read(P["model_cache"]/name/"refs/main").strip()==revision, name)
    chunks = {x["chunk_id"]:x for x in rows(CH)}
    check(len(chunks)==4867, "Chunk integrity")
    inputs = {}
    for name in ("agent","planner_disabled"):
        records = rows(T3/f"{name}_results.jsonl")
        traces = rows(T3/f"{name}_traces.jsonl")
        for q,r,t in zip(questions,records,traces,strict=True):
            for key in ("question_id","question"):
                check(q[key]==r[key]==t[key],key)
            check(r["run_id"]==t["run_id"]==a["run_id"] and t["cycles"]<=3 and
                  t["backend_calls"]==r["tool_calls"]==len(t["calls"]) and t["stop_reason"],"Trace mismatch")
            check(r["system"]==("agent_without_verifier" if name=="agent" else "agent_without_planner"),name)
            for h in r["retrieved_chunks"]:
                check(chunks[h["chunk_id"]].items() <= h.items(), "Evidence mismatch")
            check(all(chunks[i]["text"] in r["context"] for i in r["supplied"]), "Context")
        inputs[name] = [QAResponse.model_validate(r) for r in records]
    rid = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = T4/rid
    out.mkdir()
    files = [CASES,CH, P["benchmark"],ROOT/"scripts/run_task4.py", *T3.glob("*.json*"),
             *ROOT.glob("src/**/*.py"),*ROOT.glob("prompts/*.txt"),*ROOT.glob("artifacts/indexes/**/*"),
             *P["model_cache"].glob("*/snapshots/*/model.safetensors")]
    save(out/"manifest.json",dict(run_id=rid,reason="Verify both saved Task 3 variants and evaluate stress cases",
        config=C,hardware=environment(),benchmark=stamp,upstream=a["run_id"],snapshots=b["snapshots"],
        commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
        hashes={str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in files if p.is_file()},
        location=str(out.relative_to(ROOT)),correction="BM25 then dense, k=5, exact quotation instruction"))
    print(out,flush=True)
    llm,tools = LocalLLM().load(),Toolbox()
    save(out/"stress.jsonl",list(stress(llm,tools)),True)
    for name, records in inputs.items():
        agent = AgenticQA(llm,tools,use_planner=name=="agent")
        with (out/f"{name}.jsonl").open("x") as f:
            for r in records:
                result = verify(r,agent)
                print(json.dumps(result,allow_nan=False),file=f,flush=True)
                print(name,r.question_id,result["stop"],len(result["calls"]),flush=True)


if __name__=="__main__":
    run()
