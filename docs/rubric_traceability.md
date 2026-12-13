# Assessment map
Paths relative to src/nist_qa with .py suffix. Each row carries half a mark. Future evidence names are proposals.

Requirement|Module|Notebook section|Output|Evidence|Implementation|Execution|Review
---|---|---|---|---|---|---|---
Corpus quality, provenance and cleaning|corpus/extract|01 Extraction|corpus_inventory.csv|task1_02_corpus_inventory.png|IMPLEMENTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Sparse and dense evidence indexing|retrieval/hybrid|01 Sparse and semantic search|index_statistics.json|task1_06_hybrid_retrieval.png|IMPLEMENTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Balanced 20-question benchmark|benchmark/validation|01 Frozen questions|benchmark.json|task1_07_benchmark_and_gold_reference.png|IMPLEMENTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Gold answers, citations and rationale|benchmark/freeze|01 Frozen questions|gold_reference.csv|task1_07_benchmark_and_gold_reference.png|PENDING_HUMAN_REVIEW|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Direct-LLM and RAG baseline implementations|generation/direct_qa+generation/rag_qa|02 Generative baselines|direct_llm_results.jsonl+rag_results.jsonl|task2_02_direct_llm_execution.png|IMPLEMENTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Transparent retrieval and prompt construction|retrieval/context_builder|02 Model outputs|prompt_traces.jsonl|task2_04_grounded_prompt_and_context.png|IMPLEMENTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Citations and evidence-aware output|generation/response_parser|02 Model outputs|rag_results.jsonl|task2_05_cited_answer.png|IMPLEMENTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
20-question results and failure examples|evaluation/baseline_evaluation|02 Comparison|rag_failure_analysis.jsonl|task2_07_rag_failure_case_1.png|IMPLEMENTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Three genuine tool implementations and routing|agent/router|03 Pending implementation|routes.jsonl|task3_01.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Dependent multi-hop planning and synthesis|agent/planner|03 Pending implementation|plans.jsonl|task3_02.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Bounded execution and fallback logic|agent/agent_loop|03 Pending implementation|stops.jsonl|task3_03.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Five interpretable agent traces|schemas|03 Pending implementation|traces.jsonl|task3_04.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Claim-level evidence checking|verification/verifier|04 Pending implementation|verdicts.csv|task4_01.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Bounded correction / abstention behavior|verification/correction|04 Pending implementation|corrections.jsonl|task4_02.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Eight complete stress tests|schemas|04 Pending implementation|stress_tests.json|task4_03.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Recorded before-after evidence and security analysis|verification/injection_detection|04 Pending implementation|analysis.md|task4_04.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Fair, reproducible three-system comparison|evaluation/comparative_evaluation|05 Pending implementation|comparison.csv|task5_01.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Quantitative metrics and definitions|evaluation/metrics|05 Pending implementation|metrics.csv|task5_02.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Two meaningful ablation studies|evaluation/ablations|05 Pending implementation|ablations.csv|task5_03.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
Five-case error analysis and justified conclusion|evaluation/error_analysis|05 Pending implementation|errors.md|task5_04.png|NOT_STARTED|PENDING_REMOTE_LAB_EXECUTION|PENDING_HUMAN_REVIEW
