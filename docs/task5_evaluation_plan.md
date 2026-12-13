#  Task 5 scaffolding and evaluation plan

NOT_STARTED. Use retrieval.hybrid.Search, retrieval.structured.ControlLookup, LocalLLM, schemas and evaluation.metrics. See api_contracts.md. Preserve the clean indexes. Use a separate temporary index for StressTest records.

Define the five experimental configurations:

```text
1. Direct LLM
2. Standard RAG
3. Agentic Verified QA
4. Agent without planner
5. Agent without verifier
```

The primary comparison uses the first three configurations.

The fourth and fifth configurations are the two required ablations.

All configurations must use the same frozen 20-question benchmark.

Expected full benchmark runs:

```text
3 main systems × 20 questions = 60
2 ablations × 20 questions = 40

Total = 100 benchmark responses
```

The eight stress tests are additional.

The evaluation framework must support:

- Correctness.
- Evidence grounding.
- Appropriate abstention and clarification.
- Multi-hop success.
- Median latency.
- Average retrieval tool calls.
- Category-wise results.
- Computational overhead.
- At least five annotated failure cases.
- Ranked limitations.
- Quality-versus-cost analysis.
- Deployment recommendation.

Create notebook skeleton:

```text
05_comparative_evaluation.ipynb
```

Implement reusable metrics now, but do not produce final comparative findings before Tasks 3 and 4 are complete.
