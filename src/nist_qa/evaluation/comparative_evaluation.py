"""Offline evaluation only. Keep review sheets outside all inference paths."""
import csv
import json
from statistics import mean
from ..benchmark.freeze import frozen
from ..config import ROOT,T2,T3,check,digest,read,rows
from ..schemas import QAResponse, EvaluationRecord
from ..verification.verifier import assess
from .ablations import matched, variants
from .metrics import metrics
from .retrieval_metrics import coverage

BASE=T2/"privaterecords"
REVIEWS=ROOT/"docs/recovery/proposed_reviews.csv"


def table(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def compare(records: list[EvaluationRecord]) -> dict:
    groups={}
    for x in records:
        groups.setdefault(x.response.system,[]).append(x)
    return {s:dict(n=len(g),graded=mean(x.score for x in g) if all(x.score is not None for x in g) else None)
            for s,g in groups.items()}


def evaluate(folder):
    questions,stamp=frozen()
    manifest=json.loads(read(folder/"manifest.json"))
    check(manifest["benchmark"]==stamp and manifest["upstream"]==json.loads(read(T3/"run_manifest.json"))["run_id"],"Run mismatch")
    baseline=json.loads(read(BASE/"run_manifest.json"))
    check(baseline["benchmark"]==stamp and baseline["snapshots"]==manifest["snapshots"],"Baseline mismatch")
    answers=table(BASE/"answer_review_template.csv")+table(REVIEWS)
    reviews={(x["system"],x["question_id"]):x for x in answers}
    check(len(reviews)==len(answers)==100,"Review coverage")
    claims=table(BASE/"claim_review_template.csv")
    groups=[matched(rows(BASE/f"{s}_results.jsonl"),questions) for s in ("direct_llm","rag")]
    groups.extend(variants(folder,questions))
    detail=[]
    for group in groups:
        system=group[0]["system"]
        for q,r in zip(questions,group,strict=True):
            i=q["question_id"]
            check(r["system"]==system,"Mixed system")
            a=reviews[system,i]
            if "response_hash" in a:
                check(a["response_hash"]==digest([r["behavior"],r["answer"],r["status"]]),"Stale review "+i)
                for v in assess(QAResponse.model_validate(r))["verdicts"]:
                    claims.append(dict(system=system,question_id=i,**v["claim"],verdict=v["verdict"],
                                       evidence=v["evidence_ids"],reason=v["reason"]))
            else:
                check(a["run_id"]==r["run_id"]==baseline["run_id"] and a["answer"]==r["answer"],"Baseline review")
            score=float(a["score"])
            check(score in (0,.5,1) and (score!=1 or r["behavior"]==q["expected_behavior"]),"Invalid score")
            r.update(category=q["category"],expected_behavior=q["expected_behavior"],score=score,all_hops=a["all_hops"])
            if system!="direct_llm":
                r.update(coverage(q,r.get("retrieval_pool",r["retrieved_chunks"])))
            detail.append({k:r.get(k) for k in ("system","question_id","category","expected_behavior","behavior","answer",
                "status","score","latency_ms","tool_calls","input_tokens","output_tokens","cycles","checks","corrections",
                "extra_ms","document_recall","chunk_recall","group_coverage","supplied")})
    summaries=[]
    for group in groups:
        system=group[0]["system"]
        for category in ["all",*sorted({q["category"] for q in questions})]:
            g=[r for r in group if category in ("all",r["category"])]
            cs=[x for x in claims if x["system"]==system and x["question_id"] in {r["question_id"] for r in g}]
            m=metrics(g,cs)
            m.update(system=system,category=category,
                     parsed=sum(r.get("initial_status",r["status"])=="OK" for r in g)/len(g),
                     delivered=sum(r["behavior"]=="answer" for r in g))
            m["parse_failure_rate"]=sum(r.get("initial_status",r["status"])=="PARSE_ERROR" for r in g)/len(g)
            for k in ("input_tokens","output_tokens","checks","corrections","cycles","extra_ms"):
                vals=[r[k] for r in g if r.get(k) is not None]
                m[k]=(sum(vals) if "tokens" in k else mean(vals)) if vals else None
            if category=="all" and system in ("direct_llm","rag"):
                saved=next(x for x in json.loads(read(BASE/"metrics_summary.json")) if x["system"]==system)
                for key in ("strict","graded","grounding","citation_validity","median_ms","tool_calls","document_recall","chunk_recall","parse_failure_rate","multi_hop","clarification","abstention"):
                    check(m[key]==saved[key],system+" "+key)
            summaries.append(m)
    return summaries,detail,claims
