from pydantic import BaseModel, Field


class State(BaseModel):
    question: str
    evidence_ids: list[str] = []
    cycles: int = Field(default=0, ge=0, le=3)
    corrections: int = Field(default=0, ge=0, le=2)
