# Assessment map
Paths relative to src/nist_qa with .py suffix. Each row carries half a mark. Evidence names are proposals until captured. Task 1 rows below reflect the original planning checklist. See PROJECT_STATUS.md for the verified handover.

Requirement|Module|Notebook section|Output|Evidence|Implementation|Execution|Review
---|---|---|---|---|---|---|---
Corpus quality, provenance and cleaning|corpus/extract|01 Extraction|corpus_inventory.csv|task1_02_corpus_inventory.png|IMPLEMENTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Sparse and dense evidence indexing|retrieval/hybrid|01 Sparse and semantic search|index_statistics.json|task1_06_hybrid_retrieval.png|IMPLEMENTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Balanced 20-question benchmark|benchmark/validation|01 Frozen questions|benchmark.json|task1_07_benchmark_and_gold_reference.png|IMPLEMENTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Gold answers, citations and rationale|benchmark/freeze|01 Frozen questions|gold_reference.csv|task1_07_benchmark_and_gold_reference.png|PENDING_HUMAN_REVIEW|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Direct-LLM and RAG baseline implementations|generation/direct_qa+generation/rag_qa|02 Generative baselines|direct_llm_results.jsonl+rag_results.jsonl|task2_02_direct_llm_execution.png|IMPLEMENTED|EXECUTED_IN_LAB|OWNER_CONFIRMED_AI_ASSISTED
Transparent retrieval and prompt construction|retrieval/context_builder|02 Retrieval and attribution|prompt_traces.jsonl|task2_04_grounded_prompt_and_context.png|IMPLEMENTED|EXECUTED_IN_LAB|OWNER_CONFIRMED_AI_ASSISTED
Citations and evidence-aware output|generation/response_parser|02 Retrieval and attribution|rag_results.jsonl|task2_05_cited_answer.png|IMPLEMENTED|EXECUTED_IN_LAB|OWNER_CONFIRMED_AI_ASSISTED
20-question results and failure examples|evaluation/baseline_evaluation|02 Paired results and failure analysis|rag_failure_analysis.jsonl|task2_07_rag_failure_case_1.png|IMPLEMENTED|EXECUTED_IN_LAB|OWNER_CONFIRMED_AI_ASSISTED
Three genuine tool implementations and routing|agent/router|03 Routing on all 20 questions|agent_summary.csv|task3_01.png|IMPLEMENTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Dependent multi-hop planning and synthesis|agent/planner|03 Multi-hop attempts|agent_traces.jsonl|task3_02.png|IMPLEMENTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Bounded execution and fallback logic|agent/agent_loop|03 Routing on all 20 questions|agent_summary.csv|task3_03.png|IMPLEMENTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Five interpretable agent traces|schemas|03 Five complete traces|agent_traces.jsonl|task3_04.png|IMPLEMENTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Claim-level evidence checking|verification/verifier|04 Pending implementation|verdicts.csv|task4_01.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Bounded correction / abstention behavior|verification/correction|04 Pending implementation|corrections.jsonl|task4_02.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Eight complete stress tests|schemas|04 Pending implementation|stress_tests.json|task4_03.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Recorded before-after evidence and security analysis|verification/injection_detection|04 Pending implementation|analysis.md|task4_04.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Fair, reproducible three-system comparison|evaluation/comparative_evaluation|05 Pending implementation|comparison.csv|task5_01.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Quantitative metrics and definitions|evaluation/metrics|05 Pending implementation|metrics.csv|task5_02.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Two meaningful ablation studies|evaluation/ablations|05 Pending implementation|ablations.csv|task5_03.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Five-case error analysis and justified conclusion|evaluation/error_analysis|05 Pending implementation|errors.md|task5_04.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW

## Task 2 evidence checkpoint

All four criteria have Lab execution records. Notebook sections 01–02 show the model and Direct response, 03–04 show ranking and context, 05 shows citation attribution, 06 shows the paired comparison, 07–08 cover Q03 and Q05, and 09 reports confirmed metrics. See outputs/task2 for the owner-confirmed AI-assisted review. All nine full-screen captures are embedded under Remote Lab evidence in the executed Task 2 notebook with session and account information masked. Capture 09 shows a display warning alongside the verified metrics.
