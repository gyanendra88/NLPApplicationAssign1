import json
import subprocess
from datetime import datetime,timezone
from nist_qa.config import C,ROOT,T2,T3,T4,P,read,save,guard,check,digest
from nist_qa.benchmark.freeze import frozen
from nist_qa.agent.revised import Revised,Filtered
from nist_qa.agent.tools import Toolbox
from nist_qa.generation.model import LocalLLM
from nist_qa.environment import environment


def manifest(out,stamp,reason):
    base=json.loads(read(T2/"privaterecords/run_manifest.json"))
    check(stamp==base["benchmark"] and all(C[k]==base["config"][k] for k in ("generation","embedding","retrieval")),"Configuration drift")
    for key,rev in base["snapshots"].items():
        check(read(P["model_cache"]/key/"refs/main").strip()==rev,key)
    sources=[*ROOT.glob("src/**/*.py"),*ROOT.glob("scripts/*.py"),*ROOT.glob("prompts/*.txt"),
             *ROOT.glob("data/adversarial/*.json"),*ROOT.glob("artifacts/indexes/*/index_metadata.json")]
    save(out/"manifest.json",dict(run_id=out.name,reason=reason,benchmark=stamp,config=C,hardware=environment(),
        snapshots=base["snapshots"],commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
        timestamp=datetime.now(timezone.utc).isoformat(),review="pending",location=str(out.relative_to(ROOT)),
        hashes={str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in sources}))


if __name__=="__main__":
    guard()
    data,stamp=frozen()
    out=T3/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out.mkdir()
    print(out,flush=True)
    manifest(out,stamp,"Dependent passage search and edition probes vs single retrieval")
    llm,tools=LocalLLM().load(),Toolbox()
    for name,planned in [("agent",True),("planner_disabled",False)]:
        with (out/(name+".jsonl")).open("x") as f:
            for q in data:
                backend=Filtered(tools)
                agent=Revised(llm,backend,use_planner=planned)
                r=agent.answer(q["question"],q["question_id"])
                t=agent.trace
                check(t["cycles"]<=3 and not any(c["outputs"]["error"] for c in t["calls"]),"Tool failure")
                t.update(blocked=backend.blocked,latency_ms=r.latency_ms,
                         planning_and_format_ms=r.latency_ms-r.retrieval_ms-(r.generation_ms or 0))
                print(json.dumps(dict(response=r.model_dump(),trace=t)),file=f,flush=True)
                print(name,r.question_id,r.status,r.behavior,flush=True)
