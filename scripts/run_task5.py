import sys
from datetime import datetime, timezone
import pandas as pd
import matplotlib.pyplot as plt
from nist_qa.config import ROOT,T4,T5,guard,save,digest,read
from nist_qa.evaluation.comparative_evaluation import evaluate,REVIEWS


def run(folder):
    summaries,detail,claims=evaluate(folder)
    out=T5/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out.mkdir()
    frame=pd.DataFrame(summaries)
    frame.to_csv(out/"categories.csv",index=False)
    df=frame[frame.category=="all"].set_index("system").loc[
        ["direct_llm","rag","agentic_verified","agent_without_planner","agent_without_verifier"]]
    df.to_csv(out/"systems.csv")
    for key in ("planner","verifier"):
        df.loc[["agentic_verified","agent_without_"+key]].to_csv(out/f"{key}.csv")
    pd.DataFrame(detail).to_csv(out/"matched.csv",index=False)
    pd.DataFrame(claims).to_csv(out/"claims.csv",index=False)
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout="constrained")
    df.index=["Direct","RAG","Verified","No planner","No verifier"]
    for ax,cols,title in zip(axes,[["strict","graded"],["median_ms"]],
                           ["Answer quality (20 questions)","Median latency (ms, 20 questions)"]):
        df[cols].plot.barh(ax=ax,color=["#116763","#cf6a2d"],title=title)
        ax.invert_yaxis()
        for bars in ax.containers:
            ax.bar_label(bars,fmt="%.3f" if len(cols)==2 else "%.0f",padding=3)
        ax.set_xlim(0,1 if len(cols)==2 else df.median_ms.max()*1.3)
    fig.savefig(out/"comparison.png",dpi=150)
    files=[REVIEWS,*folder.glob("*.json*"),*ROOT.glob("src/nist_qa/evaluation/*.py"),ROOT/"scripts/run_task5.py",
           *ROOT.glob("outputs/task2/privaterecords/*review_template.csv"),*ROOT.glob("outputs/task2/privaterecords/*results.jsonl")]
    save(out/"manifest.json",dict(run_id=out.name,verification=folder.name,reason="Matched offline review",
         upstream_manifest=read(folder/"manifest.json"),location=str(out.relative_to(ROOT)),
         hashes={str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in files}))
    print(out)
    print(df[["n","strict","graded","grounding","median_ms","tool_calls"]])


if __name__=="__main__":
    guard()
    run(T4/sys.argv[1])
