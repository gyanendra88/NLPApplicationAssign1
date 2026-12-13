#  Task 4 scaffolding for Lakshay

NOT_STARTED. Use retrieval.hybrid.Search, retrieval.structured.ControlLookup, LocalLLM, schemas and evaluation.metrics. See api_contracts.md. Preserve the clean indexes. Use a separate temporary index for StressTest records.

Document the required implementation:

- Atomic claim decomposition.
- Independent evidence verification.
- Supported verdict.
- Contradicted verdict.
- Not-established verdict.
- Version-aware evidence checking.
- Maximum two corrective attempts.
- Additional retrieval where appropriate.
- Before-and-after answer preservation.
- Safe abstention or clarification.
- Prompt-injection resistance.

Document that corrective retrieval must respect the overall three-cycle retrieval/planning budget where the agent and verification loops are integrated.

Prepare a separate adversarial corpus mechanism.

Do not modify the eight original PDFs.

The eventual stress benchmark must contain eight tests:

| Stress category | Count |
|
