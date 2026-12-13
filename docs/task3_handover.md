#  Task 3 scaffolding for Mandhumita

NOT_STARTED. Use retrieval.hybrid.Search, retrieval.structured.ControlLookup, LocalLLM, schemas and evaluation.metrics. See api_contracts.md. Preserve the clean indexes. Use a separate temporary index for StressTest records.

Document the required implementation:

- Dynamic query classification.
- Planner and router.
- Genuine sparse search tool.
- Genuine dense search tool.
- Genuine structured control lookup.
- Dependent multi-hop query decomposition.
- Intermediate evidence state.
- Maximum three planning and retrieval cycles.
- Explicit stopping conditions.
- Clarification and abstention.
- At least five representative agent traces.
- Successful and unsuccessful multi-hop examples.
- Planner-disabled ablation support.

Define the agent trace schema containing:

```text
Question
Query classification
Plan
Iteration number
Tool name
Tool input
Tool output
Retrieved evidence IDs
Intermediate result
Next action
Stop reason
Elapsed time
```

Explain that runtime decisions must come from the actual query and intermediate evidence, not benchmark category labels or predetermined question-ID mappings.

Create notebook skeleton:

```text
03_agentic_planning.ipynb
```

Include aim, required sections and TODO cells.

Do not generate artificial traces.
