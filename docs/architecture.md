# Architecture
Planning, verification and comparative evaluation are planned. Dependencies flow through schemas and config. Only evaluation joins gold data.
```mermaid
flowchart TD
    A[NIST Source PDFs] --> B[PDF Extraction]
    B --> C[Cleaning and Section Parsing]
    C --> D[Evidence Chunks]

    D --> E[BM25 Index]
    D --> F[MiniLM Embeddings]
    F --> G[FAISS Index]
    D --> H[Structured Control Catalog]

    Q[User Question] --> I[Direct LLM]
    Q --> J[Standard RAG]
    Q --> K[Agentic Planner]

    E --> J
    G --> J
    J --> L[Context Builder]
    L --> M[Shared Qwen Model]

    K --> N[Tool Router]
    N --> E
    N --> G
    N --> H
    N --> O[Multi-Step Evidence State]
    O --> M

    M --> P[Claim Verification]
    P --> R{Evidence Sufficient?}
    R -->|Yes| S[Grounded Response]
    R -->|No| T[Bounded Self-Correction]
    T --> P
    T -->|Limit Reached| U[Abstain or Clarify]

    I --> V[Comparative Evaluation]
    J --> V
    S --> V
    U --> V
```
