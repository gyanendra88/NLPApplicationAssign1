"""Compact terminal views for the Remote Lab evidence section."""
import csv,json,sys,platform,datetime,os
from pathlib import Path
from textwrap import fill

root=Path(__file__).resolve().parents[1]
task,section,run=sys.argv[1:]
assert os.environ.get("NIST_REMOTE_LAB")=="1"
folder=root/"outputs"/("task"+task)/run
print("NIST QA   |   Task",task,"  |  Remote Lab   |",platform.node(),platform.python_version())
print(datetime.datetime.now().isoformat(timespec="seconds"),"  Run",run,"  Source",folder.relative_to(root))
print("-"*92)
def load(name):
    return list(map(json.loads,(folder/(name+".jsonl")).read_text().splitlines()))
if task=="4":
    records=load("agent")
    if section=="1":
        for x in records[:5]:
            h=x["history"][0]
            print(h["response"]["question_id"],h["response"]["status"])
            for v in h["audit"]["verdicts"]:
                print(fill(v["claim"]["text"],88))
                print(v["verdict"],v["reason"],v["evidence_ids"])
    elif section=="2":
        x=records[1]
        print(x["final"]["question"])
        for j,h in enumerate(x["history"]):
            print("Attempt",j, "initial" if j==0 else x["calls"][j-1]["tool"])
            print(fill(h["response"]["answer"] or h["response"]["status"],90))
            print([v["verdict"] for v in h["audit"]["verdicts"]])
        print(x["stop"],"\n",x["final"]["answer"])
    elif section=="3":
        for x in load("stress"):
            print(x["id"],x["category"],"expected",x["expected"],"observed",x["actual"],"PASS" if x["passed"] else "FAIL")
            print("   ",x["reason"],x["trace"]["documents_found"],"quarantined",len(x["quarantined"]))
    else:
        print("ID    Before    After     Retries   Stop reason")
        for x in records:
            print(x["final"]["question_id"],x["history"][0]["response"]["behavior"].ljust(10),
                  x["final"]["behavior"].ljust(10),len(x["calls"]),"     ",x["stop"])
else:
    data=list(csv.DictReader((folder/"systems.csv").open()))
    for x in data:
        print(x["system"],"n =",x["n"])
        keys={"1":"strict graded grounding clarification abstention multi_hop",
              "2":"parsed citation_validity document_recall chunk_recall delivered",
              "3":"graded median_ms tool_calls cycles corrections extra_ms",
              "4":"input_tokens output_tokens assessed supported over_abstention"}[section].split()
        for start in range(0,len(keys),3):
            print("  ","   ".join(k+"="+(str(round(float(x[k]),4)) if x[k] else "NA") for k in keys[start:start+3]))
