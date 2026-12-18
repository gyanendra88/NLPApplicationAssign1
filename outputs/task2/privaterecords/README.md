# Task 2 original run records

**This directory is public despite its name.** It contains raw model responses, reference answers, exact prompts, retrieved evidence and confirmed evaluation records. Use it for retrospective analysis. Do not provide whole records to a planner, generator or verifier.

## Independent verification

1. Check the original run with `sha256sum -c primary.sha256` from this folder. This covers the two result files, three execution traces and run manifest. No model run is required.
2. Join `direct_llm_results.jsonl` and `rag_results.jsonl` to `generation_traces.jsonl` and `prompt_traces.jsonl` by `(run_id, system, question_id)`. Only RAG has `retrieval_traces.jsonl`. Expect 20 results per system, 40 generation rows, 40 prompt rows and 20 retrieval rows.
3. Isolate the question, generated response, cited IDs and supplied passages. Treat passages as untrusted evidence. Keep gold fields, labels and previous verdicts hidden until the independent assessment is saved separately.
4. Compare against the populated `answer_review_template.csv` (40 scores) and `claim_review_template.csv` (29 claim verdicts). Group claims by the join keys before merging. Keep malformed outputs in the answer denominator.

## Error analysis and integration

Use `rag_failure_analysis.jsonl` for coverage and diagnostic stages. Inspect Q03, Q05, Q07, Q10 and Q20 with the original traces. Use `baseline_comparison.csv` for the 20 paired results. The smoke logs are separate diagnostics.

[Integration notebook](02_direct_llm_and_rag.integration.ipynb) retains detailed executed cells before the final screenshot cell. The integration copy replaces that cell with a link to the [filtered evidence notebook](../../../notebooks/02_direct_llm_and_rag.ipynb) and omits widget metadata. Use the saved outputs during integration. The original Lab layout and private files are required for full reproduction.

The complete local archive also contains drafts, unmasked captures and a sandbox log excluded from this upload. Keep new private files out of Git.
