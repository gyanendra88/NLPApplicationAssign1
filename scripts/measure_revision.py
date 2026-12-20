"""Measure complete, warm requests in one process after regression fixes."""
from datetime import datetime,timezone
import json
from time import perf_counter
from revise_agent import manifest,Revised,Filtered,Toolbox,LocalLLM,guard,check,frozen,T3,T4,save
from revise_verification import stress,repair

guard()
questions,stamp=frozen()
run=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
print(run,flush=True)
for folder in (T3/run,T4/run):
    folder.mkdir()
    manifest(folder,stamp,"Integrated warm timing after inline role-filter regression fix")
llm,tools=LocalLLM().load(),Toolbox()
from nist_qa.retrieval.dense import encoder
encoder()
save(T4/run/"stress.jsonl",list(stress(llm,tools)),True)
for name,planned in [("agent",True),("planner_disabled",False)]:
    with (T3/run/(name+".jsonl")).open("x") as raw,(T4/run/(name+".jsonl")).open("x") as verified:
        for q in questions:
            start=perf_counter()
            filtered=Filtered(tools)
            agent=Revised(llm,filtered,use_planner=planned)
            r=agent.answer(q["question"],q["question_id"])
            before=(perf_counter()-start)*1000
            y=repair(r,filtered,llm.tokenizer)
            elapsed=(perf_counter()-start)*1000
            y.update(end_to_end_ms=elapsed,initial_ms=before)
            t=agent.trace
            check(t["cycles"]<=3 and not any(c["outputs"]["error"] for c in t["calls"]),"Failed tool")
            t.update(blocked=filtered.blocked,latency_ms=r.latency_ms,
                     planning_and_format_ms=before-r.retrieval_ms-(r.generation_ms or 0))
            print(json.dumps(dict(response=r.model_dump(),trace=t)),file=raw,flush=True)
            print(json.dumps(y),file=verified,flush=True)
            print(name,r.question_id,y["stop"],flush=True)
