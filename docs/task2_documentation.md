# Task 2 - Does adding context help?
Compare question-only generation with one hybrid pass on identical frozen inputs. Use the official chat template and greedy decoding. Whole blocks retain versions and provenance. Larger k may improve recall or add distracting text. A fluent decoder can complete familiar patterns without evidence. Parse the first JSON object from the first opening brace. Schema errors retain raw text and count as failures. No repair calls.
Confidence is categorical. Direct has no external evidence. RAG marks missing IDs, invalid IDs or evidence candidates after checking supplied membership. Raw support stays not_established until review. Complete answer_review_template.csv and claim_review_template.csv privately without changing keys. Audit omitted or duplicated claims, adding missing atomic facts with the same keys. For RAG compare each fact with cited supplied text in scope. Use supported, contradicted or not_established. Leave direct supplied support unassessed. Only mark support_reviewed when all facts are checked and supported. Do not count fallback wording as factual claims.
Score 1 for all required elements without prohibited claims, 0.5 for useful incomplete answers without material errors and 0 for errors, guesses or wrong behavior. Clarification must request the missing scope. Abstention must explain why the information is unavailable. Give partial credit for incomplete reasons. For multi-hop require both linked steps and mark all_hops yes or no. Judge direct factual quality independently of citations. Exact strings penalize paraphrases.
Strict counts ones and graded averages points over all rows. Fallback and multi-hop divide fully correct behavior by applicable cases. Grounding divides supported by assessed claims. Report coverage alongside it. Citation validity counts distinct cited IDs per answer. Each BM25 or dense invocation counts once. Timings exclude initial loading. Inspect pending counts before interpretation.
For failures compare retrieved groups, supplied groups, generated text and attribution in that order. Review candidate_stage manually. Fill failure_category, incorrect_evidence, root_cause and improvement and rerun reporting. Include at least two genuine traces and distinguish parsing from reasoning failures. If fewer than two occur, set NIST_SENSITIVITY=1 for a separate top-one diagnostic and disclose that supplementary failures may not satisfy the primary rubric. Keep primary results intact.

## Confirmed results

See the [Task 5 baseline table](task2_results/task5_baselines.csv), [category metrics](task2_results/category_metrics.csv), [summary](task2_results/metrics_summary.json) and [comparison chart](task2_results/overview.png). The [executed notebook](../notebooks/02_direct_llm_and_rag.ipynb) retains execution counts and all nine filtered Lab screenshots. Use the embedded filtered copies for submission. The standalone folder has eight original captures and lacks 06. Do not refresh the notebook from that directory. The full private evidence archive and unmasked notebook remain ignored.

## Reproducing the Lab run

The raw experiment traces and populated review sheets remain private. Full reproduction requires the original private run files under `outputs/task2/`, including benchmark-linked responses, retrieval and prompt traces, annotations and reports. In the original Lab checkout, check the data with `(cd outputs/task2 && sha256sum -c primary.sha256)`.

Use the designated Lab with Python 3.11.18 and PyTorch 2.16.0+cpu. From the repository root with both models cached, run

```bash
conda activate nist-qa
export NIST_REMOTE_LAB=1 HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 MPLBACKEND=Agg
python scripts/check_environment.py
python scripts/check_task2.py
python scripts/audit_task2.py
```

The frozen benchmark and corpus hashes are in [the benchmark manifest](../data/benchmark/benchmark_manifest.json). The reviewed file `outputs/task2/run_manifest.json` records the environment, hashes and run ID `ccbfb4b57581598378366fc80c3af2199ddbe374d65d3d6b0b2d433cb1f9ec7e`.

The original Task 1 setup instructions include corpus preparation. Skip preparation and freezing for this existing checkout. Run `python scripts/check_task2.py` to verify the frozen inputs and load the cached models. Use the generation runner only for a fresh experiment. For this archived run the notebook reads saved records. A reporting fix for undefined coverage changed the source digest after inference. Do not resume this run with changed code. Avoid simultaneous runs. Keep the exact source, prompts, model snapshots, libraries and four CPU threads for resume.

The non-benchmark smoke question exposed malformed nested JSON. The final prompts request behavior, answer and citations. Direct receives just the question in the user turn. RAG receives whole evidence blocks followed by the question and a repeated output format. The parser retains optional claims and defaults missing arrays to empty. This makes a missing citation visible even when parsing succeeds. The model may still invent IDs. No generated text is repaired. The smoke tests exposed copied placeholder tags and invalid nested citation fields. Both prompts were simplified before benchmark execution. The smoke logs remain under `outputs/task2/`.

## Reviewing without changing raw responses

Compare every answer with required elements, prohibited claims and expected behavior. Use the answer template for scores. In the claim template add one row per distinct factual assertion, retaining run_id, system and question_id. For citations use a list such as `['id']` with IDs actually cited by the response. Check the supplied passage, revision and scope. Record unsupported assertions without a matching citation as not_established. Do not silently substitute a better passage. Review direct answers for correctness only. Leave their supplied-evidence verdicts blank.

Set claims_complete to yes on a RAG answer only after auditing the whole answer for missing facts. This field confirms coverage even when some claims fail. A reviewed support flag requires a parsed answer, a positive coverage audit, at least one claim, all verdicts supported, valid supplied citations for each fact and no invalid response citations. An empty claim table makes grounding undefined. A false raw flag means support has yet to be established. Refresh reports after human approval. Retain original JSONL and any failed attempts. Treat claim assessment coverage as coverage of listed claims until the completeness audit is done.

## Archived run

Use the [Task 5 loader and recovery audit](../outputs/task2/README.md) for the canonical outputs. The four files in `task2_results/` remain compatible with older links. The public notebook omits detailed cell outputs, including the paired answers. Retain the private executed copy for final assembly and use only filtered screenshots. Never upload the private notebook unchanged.
