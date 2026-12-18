# Task 2 baseline handover for Madhumita

Use [task5_baselines.csv](task5_baselines.csv) for the two comparison rows and [category_metrics.csv](category_metrics.csv) for the five categories per system. [metrics_summary.json](metrics_summary.json) includes recall and citation metrics. [baseline_validation.csv](baseline_validation.csv) adds review status, parse counts and token totals. See the [chart](figures/overview.png), [manifest](run_manifest.json), [historical test log](tests.log) and [inventory](artifact_inventory.csv). The inventory covers the preserved run and supporting files, excluding itself and this guide. Private entries describe files available only in the authorized checkout.

## Read-only import

Run from the repository root in the designated Lab. The Task 5 runner and comparison function are stubs. This checks the existing export contract independently.

```python
import csv, json
from pathlib import Path

folder = Path("outputs/task2")
lock = json.loads(Path("data/benchmark/benchmark_manifest.json").read_text())
manifest = json.loads((folder / "run_manifest.json").read_text())
assert manifest["benchmark"] == lock and lock["status"] == "FROZEN"
with (folder / "task5_baselines.csv").open(newline="") as stream:
    rows = list(csv.DictReader(stream))
assert len(rows) == 2 and {r["system"] for r in rows} == {"direct_llm", "rag"}
for r in rows:
    assert r["run_id"] == manifest["run_id"]
    assert (r["benchmark_hash"], r["corpus_hash"]) == (lock["benchmark"], lock["corpus"])
    assert (int(r["total_questions"]), int(r["pending_scores"])) == (20, 0)
    assert dict(json.loads(r["generation_settings"]), model_name=r["model_name"]) == manifest["config"]["generation"]
    print(r["system"], float(r["graded_correctness"]), float(r["grounding_rate"]) if r["grounding_rate"] else None)
```

CSV rates are fractions. Blank and JSON null mean unavailable. Compare on the frozen question IDs Q01–Q20 and match model revision and settings. Keep distinct run IDs for other systems. Add verified QA and the planner-disabled and verifier-disabled ablations after review. Task 3 parse success includes deterministic fallbacks and cannot establish accuracy.

## Recovery audit

At inspection, local and remote main matched at 4c36117. Only .gitkeep was tracked here because outputs/** ignored the run. All primary records survived locally. Four files already tracked under docs/task2_results match their counterparts here byte for byte. Both paths support existing documentation and scripts. The owner approved the nine selected files for publication.

The six primary SHA-256 checks passed. Independent file checks matched the eight PDF hashes as a group, corpus preparation fingerprint, 4,867 chunks, benchmark v1.0, run ID and CPU configuration. Both systems covered each question once. All 40 prompts and 40 generation traces matched results, as did 20 RAG retrieval traces. Direct used no context. RAG used 384-dimensional MiniLM queries, BM25 and dense top 20 each, reciprocal rank fusion (60), top five and a 3,000-token context limit. Qwen/Qwen2.5-0.5B-Instruct used CPU float32 per model code, four threads, greedy decoding, seed 42 and up to 384 new tokens on Python 3.11.18.

The saved source hashes differ for baseline_evaluation.py (documented coverage fix), agent/{state,router,tools,planner,agent_loop}.py and agent_planner.txt. Baseline prompts and generation code match. Preserve the original manifest. Do not resume this run with current sources. The historical test log records 21 passes in 3.40 seconds. No new inference, retrieval or test run was used.

| Checked measure | Direct | RAG |
|---|---:|---:|
| Parsed / 20 | 4 (16 failures) | 16 (4 failures) |
| Full credit / 20 | 0 | 0 |
| Mean score / question | 2.5% | 5% |
| Multi-hop, clarification, abstention (each / 4) | 0 each | 0 each |
| Supported / assessed | N/A | 6/29 |
| Assessed / eligible | N/A | 29/29 |
| Valid cited IDs / cited IDs | N/A | 17/19 |
| Mean document / chunk recall across 16 evidence-bearing questions | N/A | 90.625% / 12.5% |
| Median end-to-end ms excluding loading | 3561.7778 | 3201.3776 |
| Mean retrieval calls | 0 | 2 |

All targets match at reported precision. Parsing improved 60 percentage points. The observed 10.12% lower RAG median does not establish a cause. Full credit requires a complete correct answer and appropriate behavior, including both hops where applicable. Graded scores include malformed answers at zero. Only Direct Q05 and RAG Q14/Q16 received half credit. Conflict improved from 0 to 25% graded, multi-hop fell from 12.5% to zero and other categories stayed at zero.

The owner confirmed the AI-assisted answer and claim reviews. No scores or verdicts remain pending. Q03–Q05 each contributed two supported claims. The other 23 were not established, none contradicted. Malformed outputs were excluded from claim assessment. Identifier membership alone cannot establish semantic support.

## Private analysis and submission

Ask Gyanendra for restricted Lab access to the original directory. Verify with `(cd outputs/task2 && sha256sum -c primary.sha256)`. Join the two results files and answer_review_template.csv by run_id, system and question_id. Group claim_review_template.csv by those keys before joining. Use baseline_comparison.csv for the paired display and rag_failure_analysis.jsonl for retrieval and error analysis. Exclude pre_review, pending_confirmation and proposed drafts. Never feed joined gold fields into generation or verification.

Q03 had DOC06_P0032_C001 but failed to enumerate the steps. Q05 returned only DOC01, missing DOC07 (half the documents and zero complete groups). Q07 copied a placeholder, Q10 guessed an edition with invalid attribution and Q20 invented a private budget. Preserve these examples and the original traces.

The public notebook has 18 execution counts and nine filtered captures. The private executed copy retains the detailed paired outputs. Use those results in the integrated Lab notebook with filtered evidence. The standalone folder lacks capture 06, so its current contents cannot satisfy the notebook's nine-file loop. See the [submission checklist](../../docs/rubric_traceability.md).

## Sanitized JSONL for team analysis

These derivatives support coordination and evaluation only. Keep scores, categories and review fields out of model inputs. The original files at the root of this directory remain private. Use the paths below even in the Lab checkout.

| File | Rows | Contents |
|---|---:|---|
| [Direct results](sanitized/direct_llm_results.jsonl) | 20 | Parsed answers, behavior, citations, status, latency, tool calls and reviewed score |
| [RAG results](sanitized/rag_results.jsonl) | 20 | Same fields plus counts of reviewed claims by verdict |
| [Generation trace](sanitized/generation_traces.jsonl) | 40 | Input and output tokens, generation and total milliseconds, status |
| [Retrieval trace](sanitized/retrieval_traces.jsonl) | 20 | RAG only. Ranked chunks, page ranges, sparse and dense scores and ranks, fused score, supplied and dropped IDs, time and calls |
| [Prompt trace](sanitized/prompt_traces.jsonl) | 40 | SHA-256 of UTF-8 prompt and context, context token count. Direct has no context hash |
| [RAG failure analysis](sanitized/rag_failure_analysis.jsonl) | 20 | Coverage, recall, candidate stage and five owner-confirmed failure categories |

Join each result to its traces by `(run_id, system, question_id)`. Pair systems on question ID within the same frozen benchmark. The results combine parsed execution fields with scores from the confirmed answer sheet and RAG verdict counts from the confirmed claim sheet. A null answer indicates a parse failure. Invalid free-text citation IDs are null with validity preserved. Zero assessed claims do not imply zero grounding. Missing recall is inapplicable. Candidate stages are diagnostic suggestions, and a null reviewed category means no category was assigned.

Raw completions, prompts, context, embeddings, reference answers, full reviews and error messages stay private. These exports cannot reconstruct the original prompts or replace the submission evidence.
