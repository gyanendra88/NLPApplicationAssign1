# Viva
- Why BM25? Rare exact terms receive more weight with length normalization and diminishing returns for repetition.
- Why two tokenizers? Encoder and decoder vocabularies impose separate limits. Overlap reduces boundary loss but repeats evidence.
- What does FAISS search? MiniLM embeddings represent meaning numerically. A dot product of unit vectors equals cosine similarity.
- Why RRF? Reciprocal ranks combine incomparable scores without fitting weights.
- Why can RAG hallucinate? Retrieved text may be incomplete and the decoder predicts likely continuations.
- Does citation confidence imply truth? A real supplied ID establishes traceability only. Humans check meaning and edition.
- Why freeze a balanced benchmark? It limits tuning on observed failures. Four cases per category still give unstable estimates.
- Why measure more than accuracy? A correct answer can lack grounding and extra calls may increase latency.
