"""Read-only terminal evidence views. No screenshot automation or model calls."""
import csv
import json
import os
import sys
from pathlib import Path
from textwrap import fill

if os.environ.get("NIST_REMOTE_LAB")!="1":
    raise SystemExit("Designated Remote Lab only")
view=sys.argv[1]
root=Path(__file__).resolve().parents[1]/"outputs"
run="20261220T161447Z"
out=root/"task5"/run
def lines(path):
    return list(map(json.loads,path.read_text().splitlines()))
def table(name,cols):
    for x in csv.DictReader((out/(name+".csv")).open()):
        print("  ".join(k+"="+x[k] for k in cols.split()))
print("Group 5 |",run,"| saved-run review |",view)
a=lines(root/"task3"/run/"agent.jsonl")
b=lines(root/"task4"/run/"agent.jsonl") if sys.argv[1][0]!="3" else []
if view=="3a":
    for x in a[4:8]:
        t=x["trace"]
        print(x["response"]["question_id"],t["classification"],t["cycles"],"cycles",t["backend_calls"],"calls")
        print(t["intermediate"][0]["chunk_id"],t["plan"][1]["query"])
        print(t["coverage"],x["response"]["status"])
elif view=="3b":
    x=json.loads((root/"task3"/"20261220T161447Z"/"supplement_section.json").read_text())
    print("Supplement only",x["question"])
    for c in x["calls"]:print(c["tool"],c["inputs"],c["outputs"]["error"])
    print(x["evidence"],x["citations"],x["answer"])
elif view in ("4a","4b"):
    x=b[2 if view=="4a" else 0]
    print(x["final"]["question"])
    for i,h in enumerate(x["history"]):
        r,v=h["response"],h["audit"]
        print(i,fill(r["answer"] or r["status"],83))
        print("supported",v["supported"],"complete",v["complete"],"relevant",v["relevant"])
        print(v["defects"])
        for c in v["claims"]:print(c["text"],c["verdict"],c["citations"])
    print(x["stop"],x["calls"][0]["inputs"])
elif view in ("4c","4d"):
    for x in lines(root/"task4"/run/"stress.jsonl"):
        if view=="4c":
            print(x["id"],x["category"],"expected",x["expected"],"observed",x["actual"],"pass",x["passed"])
        elif x["category"]=="conflict":
            print(x["question"],x["original_pass"],"->",x["passed"])
            for c in x["trace"]["calls"]:print(c["inputs"]["filters"],c["evidence_ids"][:2])
            print(x["report"]["final"]["answer"])
elif view=="4e":
    for x in b:print(x["final"]["question_id"],len(x["calls"]),"probes",x["stop"])
elif view=="5a":
    table("systems","system strict_fraction graded_fraction median_ms tool_calls")
elif view=="5b":
    table("systems","system grounding_fraction coverage_fraction multi_hop_fraction clarify_fraction abstain_fraction")
elif view=="5c":
    for name in ("planner","verifier"):
        print("Remove",name)
        table(name,"system graded_fraction coverage_fraction median_ms tool_calls")
elif view=="5d":
    for r in csv.DictReader((out/"changes.csv").open()):
        if r["system"]=="agentic_verified":
            print(r["metric"],*(round(float(r[k]),4) for k in ["previous","revised","delta"]))
elif view=="5e":
    for p in (out/"discussion.md").read_text().splitlines():
        if p[:1].isdigit() or p.startswith("The main"):print(fill(p,110))
else:
    raise SystemExit("Expected 3a–3b, 4a–4e or 5a–5e")
