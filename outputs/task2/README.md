# Task 2 · Direct LLM and RAG results

For Task 5, start with [task5_baselines.csv](task5_baselines.csv). It contains one row per system for the same 20 frozen questions (Q01–Q20, benchmark v1.0). Both systems used Qwen/Qwen2.5-0.5B-Instruct. Direct used no retrieval. RAG combined BM25 and dense retrieval to select five chunks per question.

## Confirmed results

Gyanendra confirmed the AI-assisted evaluation. RAG produced more parseable responses, but neither system earned full credit on any question.

| Metric | Direct LLM | RAG |
|---|---:|---:|
| Successfully parsed | 4/20 | 16/20 |
| Strict accuracy | 0% | 0% |
| Mean graded score | 2.5% | 5% |
| Supported claims / assessed claims | N/A | 6/29 |
| Valid citation IDs / cited IDs | N/A | 17/19 |
| Median latency | 3,561.78 ms | 3,201.38 ms |
| Mean retrieval calls | 0 | 2 |

Both systems scored 0/4 each on multi-hop success, appropriate clarification and appropriate abstention. Failed parses earned zero answer credit and contributed no claims. A valid citation ID alone does not establish support.

## Question-level analysis

| Sanitized files | Contents |
|---|---|
| [Direct results](sanitized/direct_llm_results.jsonl) and [RAG results](sanitized/rag_results.jsonl) | 20 answers per system with status, score, citations and latency. A null answer indicates a failed parse. |
| [Generation traces](sanitized/generation_traces.jsonl) and [prompt traces](sanitized/prompt_traces.jsonl) | 40 rows each with timings, token counts or prompt and context hashes. |
| [Retrieval traces](sanitized/retrieval_traces.jsonl) | 20 RAG searches with chunk IDs, ranks, scores and supplied context IDs. |
| [RAG failure analysis](sanitized/rag_failure_analysis.jsonl) | 20 rows with recall and coverage. Reviewed failures cover Q03, Q05, Q07, Q10 and Q20. |

Join results to traces on `(run_id, system, question_id)`. Compare systems by `question_id` after matching benchmark hashes. CSV rates are fractions. Blank rates are unavailable.

Use these files for team evaluation only. Keep scores, categories and review labels out of model inputs. Raw prompts, completions, evidence text and review sheets remain private.

## Supporting files

- [Category results](category_metrics.csv) · [Full metrics](metrics_summary.json) · [Comparison chart](figures/overview.png)
- [Run settings](run_manifest.json) · [Validation summary](baseline_validation.csv) · [Test log](tests.log) · [Artifact inventory](artifact_inventory.csv)
