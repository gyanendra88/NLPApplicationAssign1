from pydantic import BaseModel, Field

from ..schemas import RetrievalResult


class Step(BaseModel):
    """One planned retrieval step. depends_on points at an earlier step index."""

    goal: str
    query: str
    document_id: str | None = None
    control_id: str | None = None
    depends_on: int | None = None
    attempts: int = 0
    done: bool = False


class State(BaseModel):
    question: str
    evidence_ids: list[str] = []
    cycles: int = Field(default=0, ge=0, le=3)
    corrections: int = Field(default=0, ge=0, le=2)
    steps: list[Step] = []
    # evidence found per step, kept separately so a later step can read it
    found: dict[int, list[RetrievalResult]] = {}
    backend_calls: int = 0
    retrieval_ms: float = 0

    def add(self, step, hits):
        self.found.setdefault(step, [])
        for h in hits:
            if h.chunk_id not in self.evidence_ids:
                self.evidence_ids.append(h.chunk_id)
                self.found[step].append(h)

    def documents(self):
        return sorted({h.document_id for hits in self.found.values() for h in hits})
