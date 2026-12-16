"""Check confirmed annotations against saved inference without rerunning generation."""
import json
from collections import Counter

import pandas as pd

from nist_qa.config import T2, check, guard, read, rows
from nist_qa.evaluation.baseline_evaluation import report


def validate():
    guard()
    folder = T2
    manifest = json.loads(read(T2 / "run_manifest.json"))
    systems = ("direct_llm", "rag")
    data = [r for s in systems for r in rows(T2 / f"{s}_results.jsonl")]
    answers, claims = [
        pd.read_csv(folder / f"{kind}_review_template.csv", dtype=str, keep_default_na=False)
        for kind in ("answer", "claim")
    ]
    check(len(data) == len(answers) == 40 and len(claims) == 29, "Incomplete inputs")
    check(all(r["run_id"] == manifest["run_id"] for r in data), "Run mismatch")
    check(claims.system.eq("rag").all() and not claims.duplicated().any(), "Claim keys")

    for r in data:
        a = answers[(answers.system == r["system"]) & (answers.question_id == r["question_id"])]
        check(len(a) == 1 and a.iloc[0].answer == r["answer"], "Response mismatch")
        if r["category"] == "multi_hop":
            check(a.iloc[0].all_hops == "no", "Hop review")
        if r["status"] != "OK":
            check(float(a.iloc[0].score) == 0, "Failed parse scored")
        if r["system"] == "rag":
            check((a.iloc[0].claims_complete == "yes") == (r["status"] == "OK"), "Review coverage")
            q = r["question_id"]
            has_fact = r["status"] == "OK" and q not in {"Q06", "Q07", "Q12", "Q17", "Q18"}
            check(has_fact == claims.question_id.eq(q).any(), q)
    # Recompute derived tables separately. Keep the original traces untouched.
    from tempfile import TemporaryDirectory
    from pathlib import Path
    from shutil import copyfile

    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        for name in ("answer_review_template.csv", "claim_review_template.csv"):
            copyfile(folder / name, work / name)
        report(data, work)
        for path in work.glob("*_traces.jsonl"):
            check(path.read_bytes() == (folder / path.name).read_bytes(), "Trace mismatch")
        for path in work.rglob("*"):
            if path.is_file() and not path.name.endswith(("_traces.jsonl", "_template.csv")):
                dest = folder / path.relative_to(work)
                dest.parent.mkdir(exist_ok=True)
                copyfile(path, dest)
    metrics = json.loads(read(folder / "metrics_summary.json"))
    for m in metrics:
        system = m["system"]
        subset = [r for r in data if r["system"] == system]
        counts = Counter(r["expected_behavior"] for r in subset)
        check(counts == {"answer": 12, "clarify": 4, "abstain": 4}, "Behavior counts")
        check(m["n"] == 20 and m["multi_n"] == 4 and m["fallback_n"] == 8, "Denominators")
        check(all(m[k] == 0 for k in ("pending", "strict", "multi_hop", "clarification", "abstention")), "Rates")
        rag = system == "rag"
        check(m["graded"] == (0.05 if rag else 0.025), "Graded score")
        check(m["parse_failure_rate"] == (0.2 if rag else 0.8), "Parse failures")
        if rag:
            check([m[k] for k in ("assessed", "supported", "not_established", "contradicted")]
                  == [29, 6, 23, 0] and m["grounding"] == 6 / 29, "Grounding")
        else:
            check(m["grounding"] is None, "Direct grounding")
        m.update(parsed=sum(r["status"] == "OK" for r in subset),
                 partial=sum(r["score"] == .5 for r in subset),
                 full=sum(r["score"] == 1 for r in subset),
                 review_status="AI-assisted, confirmed by owner",
                 run_id=manifest["run_id"], benchmark_hash=manifest["benchmark"]["benchmark"],
                 corpus_hash=manifest["benchmark"]["corpus"],
                 model=manifest["config"]["generation"]["model_name"])
        for k in ("input_tokens", "output_tokens", "context_tokens"):
            m["total_" + k] = sum(r[k] for r in subset)
        print(system, m["parsed"], m["partial"], m["total_input_tokens"],
              m["total_output_tokens"], m["total_context_tokens"])
    pd.DataFrame(metrics).to_csv(folder / "baseline_validation.csv", index=False)


if __name__ == "__main__":
    validate()
