"""Export Task 5 baseline columns, keeping unavailable metrics blank."""
import json

import pandas as pd

from nist_qa.config import T2, guard, read


def export():
    guard()
    manifest = json.loads(read(T2 / "run_manifest.json"))
    generation = manifest["config"]["generation"].copy()
    model = generation.pop("model_name")
    snapshot = manifest["snapshots"]["models--" + model.replace("/", "--")]
    table = []
    for m in json.loads(read(T2 / "metrics_summary.json")):
        table.append(dict(
            system=m["system"], run_id=manifest["run_id"],
            benchmark_hash=manifest["benchmark"]["benchmark"],
            corpus_hash=manifest["benchmark"]["corpus"],
            model_name=model, model_revision=snapshot,
            generation_settings=json.dumps(generation, sort_keys=True),
            total_questions=m["n"], pending_scores=m["pending"],
            strict_accuracy=m["strict"], graded_correctness=m["graded"],
            grounding_rate=m["grounding"], assessment_coverage=m["assessment_coverage"],
            appropriate_fallback_rate=m["fallback"], clarification_rate=m["clarification"],
            abstention_rate=m["abstention"], multi_hop_success=m["multi_hop"],
            median_latency_ms=m["median_ms"], average_tool_calls=m["tool_calls"],
            parse_failure_rate=m["parse_failure_rate"], error_count=m["errors"],
        ))
    pd.DataFrame(table).to_csv(T2 / "task5_baselines.csv", index=False)


if __name__ == "__main__":
    export()
