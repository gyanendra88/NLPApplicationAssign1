# Tasks 4 and 5 handover for Madhumita

Use the [Lab environment and frozen identities](../docs/task2_documentation.md) and [shared interfaces](LAKSHAY_TASK3_AI_HANDOFF.md). Preserve the primary run. The raw responses in outputs/task2 contain evaluation fields joined after generation. Never pass complete records, gold answers or required evidence lists into the verifier or planner. Use question, generated output, cited supplied text and allowed tools.

## Task 4

Decompose factual statements independently of any model-supplied claims. Return VerificationVerdict with claim, verdict, evidence IDs and reason. Check exact membership and semantic support in the correct edition. Keep supported, contradicted and not_established distinct. Missing support alone cannot demonstrate contradiction. Verify relevance and completeness separately. Q03 and Q05 both contain grounded statements yet miss the question. Q07 copies a placeholder. Q10 invents an ID and guesses an edition. Q20 invents a private amount.

Preserve original and revised answers and evidence. Allow at most two corrective attempts with targeted retrieval or revised prompts. Clarify or abstain on unresolved evidence. Keep adversarial data separate. Record at least eight stress tests with expected and observed behavior, two each for embedded injection, conflicting evidence, ambiguity and out-of-scope questions. Treat retrieved text as untrusted. Show before/after examples, claim verdicts, correction logs and residual failures.

## Task 5

The owner confirmed the AI-assisted judgments. Start with the [aggregate loader and validation notes](../outputs/task2/README.md). For authorized private analysis use outputs/task2/answer_review_template.csv, claim_review_template.csv, baseline_validation.csv, category_metrics.csv, rag_failure_analysis.jsonl and task5_baselines.csv. Ignore historical drafts under pending_confirmation and pre_review. The 20 scored rows per system include malformed responses at zero. Strict counts full credit and graded averages 0, 0.5 and 1. Each category contains four items. Clarification and abstention each use four opportunities. Multi-hop requires both steps on four items.

The confirmed AI-assisted assessment gives 0% strict for both and 2.5% versus 5% graded. Direct supplied-context grounding is undefined. RAG has 6 supported of 29 claims from parsed answers, 23 not established and zero contradicted. All 29 were assessed. Four malformed RAG completions are excluded from that denominator. Separately 17/19 distinct per-answer IDs were supplied. Direct and RAG median latency was 3561.78 and 3201.38 ms with 0 and 2 tool calls on average. Use evaluation.metrics.metrics with identical denominators. Report hardware, snapshots, prompts, token costs and settings for all systems.

Compare all three systems on the same frozen 20 questions. Run planner-disabled and verifier-disabled ablations and report quality and cost. Analyze at least five errors by category and rank limitations before recommending a configuration. No agentic gain has been measured yet. Produce one executed notebook, matching PDF and full-screen Lab evidence using the assignment naming convention. Include references and AI assistance disclosure. Keep populated files private until approved.
