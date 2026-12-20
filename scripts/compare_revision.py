import sys
import pandas as pd
import matplotlib.pyplot as plt
from revise_agent import manifest
from nist_qa.config import ROOT,T3,T4,T5,guard,rows,read,save,check,digest
from nist_qa.benchmark.freeze import frozen
from nist_qa.evaluation.revision import evaluate,summary,PREVIOUS,PILOT
import json


def compute(run):
    guard()
    data,stamp=frozen()
    records,claims=evaluate(run)
    out=T5/run
    out.mkdir()
    manifest(out,stamp,"Five matched configurations with provisional offline assessment")
    m=json.loads(read(out/"manifest.json"))
    m.update(verification=run,pilot=PILOT,prior=PREVIOUS)
    files=[ROOT/"docs/revision/answer_proposals.csv",*ROOT.glob("outputs/task[34]/"+run+"/*.jsonl"),
           *ROOT.glob("outputs/task2/privaterecords/*_results.jsonl"),*ROOT.glob("outputs/task2/privaterecords/*review_template.csv")]
    m["inputs"]={str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in files}
    save(out/"manifest.json",m)
    pd.DataFrame(records).to_csv(out/"matched.csv",index=False)
    pd.DataFrame(claims).to_csv(out/"claim_proposals.csv",index=False)
    systems=["direct_llm","rag","agentic_verified","agent_without_planner","agent_without_verifier"]
    summaries=[]
    for system in systems:
        for cat in ["all",*sorted({q["category"] for q in data})]:
            g=[x for x in records if x["system"]==system and cat in ("all",x["category"])]
            summaries.append(dict(system=system,category=cat,**summary(g)))
    df=pd.DataFrame(summaries)
    df.to_csv(out/"categories.csv",index=False)
    full=df[df.category=="all"].set_index("system")
    full.to_csv(out/"systems.csv")
    for name in ("planner","verifier"):
        full.loc[["agentic_verified","agent_without_"+name]].to_csv(out/(name+".csv"))
    old=pd.read_csv(T5/PREVIOUS/"systems.csv").set_index("system")
    comparisons=[]
    for system in ("agentic_verified","agent_without_verifier"):
        a,b=old.loc[system],full.loc[system]
        for k in ("strict","graded","multi_hop","supported","assessed","assessment_coverage","abstention","median_ms","tool_calls","unsupported","repairs","complete","both_documents","all_groups","stress"):
            if k=="stress" and system!="agentic_verified":
                continue
            if k=="stress":
                before,after=[sum(x["passed"] for x in rows(T4/d/"stress.jsonl"))/8 for d in ("20261220T141705Z",run)]
            elif k in ("both_documents","all_groups"):
                count=0
                for q,r in zip(data,rows(T3/"agent_results.jsonl"),strict=True):
                    if q["category"]!="multi_hop":continue
                    hits=r["retrieved_chunks"]
                    docs={h["document_id"] for h in hits}
                    ids={h["chunk_id"] for h in hits}
                    count+=set(q["supporting_document_ids"])<=docs if k=="both_documents" else all(ids.intersection(e["chunk_ids"]) for e in q["supporting_evidence"])
                before,after=count/4,b[k]
            elif k=="complete":
                before,after=0,b[k]
            elif k=="repairs":
                if system!="agentic_verified":continue
                before,after=0,b[k]
            elif k=="unsupported":
                before,after=a.unsupported,b.assessed-b.supported
            else:
                before,after=a[k],b[{"assessment_coverage":"assessment","abstention":"abstain"}.get(k,k)]
            comparisons.append(dict(system=system,metric=k,previous=before,revised=after,delta=after-before))
    pd.DataFrame(comparisons).to_csv(out/"changes.csv",index=False)
    stress=rows(T4/run/"stress.jsonl")
    pd.DataFrame([{k:x[k] for k in ("id","category","expected","original","original_pass","actual","passed","reason")} for x in stress]).to_csv(out/"stress.csv",index=False)
    fig,ax=plt.subplots(1,2,figsize=(11,4),layout="constrained")
    full.index=["Direct","RAG","Verified","No planner","No verifier"]
    for a,keys,title in [(ax[0],["strict","graded"],"Provisional answer scores (20 each)"),
                         (ax[1],["median_ms"],"Median response time (ms)")]:
        full[keys].plot.barh(ax=a,title=title,color=["#17665f","#c56224"])
        a.invert_yaxis()
        a.set_xlim(0,1 if len(keys)==2 else full.median_ms.max()*1.35)
        for bars in a.containers:a.bar_label(bars,fmt="%.3f" if len(keys)==2 else "%.0f",padding=2)
    fig.savefig(out/"comparison.png",dpi=145)
    print(full[["strict","graded","grounding_fraction","coverage_fraction","median_ms","tool_calls"]].to_string())


if __name__=="__main__":
    compute(sys.argv[1])
