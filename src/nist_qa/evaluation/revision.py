"""Post-inference assessment. Report each rate with its own denominator."""
import csv
import json
from statistics import mean,median
from ..config import ROOT,T2,T3,T4,T5,check,digest,read,rows
from ..benchmark.freeze import frozen
from ..schemas import QAResponse
from .ablations import matched
from .metrics import ratio

BASE=T2/"privaterecords"
PREVIOUS="20261220T142254Z"
PILOT="20261220T150103Z"


def csvrows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def key(r):
    return digest([r[k] for k in ("question_id","question","behavior","status","answer","supplied")])


def summary(records):
    check(bool(records),"Empty group")
    m={"n":len(records)}
    def rate(name,num,den):
        m[name]=ratio(num,den)
        m[name+"_fraction"]=f"{num}/{den}" if den else "undefined (0/0)"
    def subset(name,items,fn):
        rate(name,sum(bool(fn(r)) for r in items),len(items))
    subset("strict",records,lambda r:r["score"]==1)
    rate("graded",sum(r["score"] for r in records),len(records))
    subset("parsed",records,lambda r:r["status"]=="OK")
    subset("parse_generated",[r for r in records if r["generated"]],lambda r:r["status"]=="OK")
    subset("routing_only",records,lambda r:not r["generated"])
    for behavior in ("abstain","clarify"):
        subset(behavior,[r for r in records if r["expected"]==behavior],
               lambda r:r["score"]==1 and r["behavior"]==behavior)
    multi=[r for r in records if r["category"]=="multi_hop"]
    subset("multi_hop",multi,lambda r:r["score"]==1 and r["all_hops"] and r["behavior"]=="answer")
    subset("both_documents",[r for r in multi if r["system"]!="direct_llm"],lambda r:r["documents"])
    subset("all_groups",[r for r in multi if r["system"]!="direct_llm"],lambda r:r["groups"])
    answerable=[r for r in records if r["expected"]=="answer"]
    subset("coverage",answerable,lambda r:r["behavior"]=="answer")
    subset("complete",answerable,lambda r:r["complete"])
    for k in ("supported","contradicted","not_established","assessed","claims","valid","citations","repairs","input_tokens","output_tokens"):
        values=[r[k] for r in records if r.get(k) is not None]
        m[k]=sum(values) if values else None
    rate("grounding",m["supported"],m["assessed"])
    rate("assessment",m["assessed"],m["claims"])
    rate("citation_validity",m["valid"],m["citations"])
    m["median_ms"]=median(r["latency_ms"] for r in records)
    for k in ("tool_calls","cycles","attempts","planning_and_format_ms","retrieval_ms","generation_ms","verification_ms","correction_ms"):
        vals=[r[k] for r in records if r.get(k) is not None]
        m[k]=mean(vals) if vals else None
    return m


def evaluate(run):
    questions,stamp=frozen()
    for path in (BASE/"run_manifest.json",T3/run/"manifest.json",T4/run/"manifest.json"):
        check(json.loads(read(path))["benchmark"]==stamp,"Frozen inputs changed")
    baseline=csvrows(BASE/"answer_review_template.csv")
    reviews=csvrows(ROOT/"docs/revision/answer_proposals.csv")
    labels={(r["system"],r["question_id"]):r for r in baseline+reviews}
    check(len(labels)==len(baseline)+len(reviews)==100,"Review mismatch")
    base_claims=csvrows(BASE/"claim_review_template.csv")
    records,claims=[],[]
    def add(q,r,system,initial,trace=None,history=None,report=None):
        i=q["question_id"]
        check(r["question"]==q["question"] and r["question_id"]==i and r["system"]==system,"Question mismatch")
        grade=labels[system,i]
        if trace is not None:
            check(grade["hash"]==key(r),"Reassess changed answer "+i)
            cs=report["claims"]
        else:
            check(grade["answer"]==r["answer"] and grade["run_id"]==r["run_id"],"Baseline drift")
            cs=[c for c in base_claims if c["system"]==system and c["question_id"]==i]
        for c in cs:
            claims.append(dict(**c)|dict(system=system,question_id=i,review="pending" if trace else "historical"))
        direct=system=="direct_llm"
        hits=initial["retrieved_chunks"]
        ids={h["chunk_id"] for h in hits}
        score=float(grade["score"])
        check(score in (0,.5,1),"Invalid score")
        records.append(dict(system=system,question_id=i,category=q["category"],expected=q["expected_behavior"],
            behavior=r["behavior"],answer=r["answer"],status=initial["status"],generated=bool(initial["prompt"]),
            score=score,complete=grade.get("complete")=="yes" if trace else score==1,all_hops=grade["all_hops"]=="yes",
            documents=set(q["supporting_document_ids"])<={h["document_id"] for h in hits},
            groups=all(ids.intersection(e["chunk_ids"]) for e in q["supporting_evidence"]),
            supported=sum(c["verdict"]=="supported" for c in cs),contradicted=sum(c["verdict"]=="contradicted" for c in cs),
            not_established=sum(c["verdict"]=="not_established" for c in cs),claims=len(cs),
            assessed=sum(bool(c["verdict"]) for c in cs),valid=0 if direct else sum(c["valid"] for c in r["citations"]),
            citations=0 if direct else len(r["citations"]),repairs=int(history["stop"]=="accepted revision" and score==1) if history else None,
            input_tokens=initial["input_tokens"],output_tokens=initial["output_tokens"],
            latency_ms=history["end_to_end_ms"] if history else r["latency_ms"],
            cycles=trace["cycles"] if trace else None,tool_calls=r["tool_calls"],attempts=len(history["calls"]) if history else None,
            planning_and_format_ms=trace["planning_and_format_ms"] if trace else None,
            retrieval_ms=initial["retrieval_ms"],generation_ms=initial["generation_ms"],
            verification_ms=history["verification_ms"] if history else None,correction_ms=history["correction_ms"] if history else None))
    for system in ("direct_llm","rag"):
        for q,r in zip(questions,matched(rows(BASE/(system+"_results.jsonl")),questions),strict=True):
            add(q,r,system,r)
    for name in ("agent","planner_disabled"):
        raw=rows(T3/run/(name+".jsonl"))
        verified=rows(T4/run/(name+".jsonl"))
        for q,x,y in zip(questions,raw,verified,strict=True):
            r,t=x["response"],x["trace"]
            check(r==y["history"][0]["response"] and t["cycles"]<=3 and len(y["calls"])<=2,"Alignment")
            if name=="agent":
                add(q,r,"agent_without_verifier",r,t,None,y["history"][0]["audit"])
            system="agentic_verified" if name=="agent" else "agent_without_planner"
            add(q,y["final"],system,r,t,y,y["final_audit"])
    check(len({(r["system"],r["question_id"]) for r in records})==100,"Matched coverage")
    return records,claims
