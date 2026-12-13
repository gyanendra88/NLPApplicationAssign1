from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DocumentRecord(BaseModel):
    document_id: str = Field(pattern="^DOC0[1-8]$")
    publication_id: str
    title: str
    revision: str
    source_url: str
    document_status: str
    sha256: str = Field(min_length=64)
    page_count: int = Field(gt=0)


class EvidenceChunk(BaseModel):
    chunk_id: str
    document_id: str
    publication_id: str
    title: str
    document_revision: str
    document_status: str
    section_id: str
    section_title: str
    parent_heading: str = ""
    page_start: int
    page_end: int
    text: str
    token_count: int
    source_url: str
    content_hash: str


class RetrievalResult(EvidenceChunk):
    rank: int
    score: float
    retrieval_method: str
    sparse_rank: int | None = None
    dense_rank: int | None = None
    bm25_score: float | None = None
    dense_score: float | None = None


class EvidenceCitation(BaseModel):
    chunk_id: str
    exists: bool | None
    valid: bool
    evidence: EvidenceChunk | None


class Claim(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", str_strip_whitespace=True)
    text: str = Field(min_length=1)
    citations: list[str] = []


class GenerationTrace(BaseModel):
    prompt: str
    raw_model_output: str
    input_tokens: int
    output_tokens: int
    generation_ms: float


class QAResponse(BaseModel):
    question_id: str | None
    question: str
    system: Literal[
        "direct_llm",
        "rag",
        "agentic_verified",
        "agent_without_planner",
        "agent_without_verifier",
    ]
    answer: str = ""
    behavior: Literal["answer", "clarify", "abstain", "error"] = "error"
    claims: list[Claim] = []
    citations: list[EvidenceCitation] = []
    evidence_supported: bool = False
    support_status: str = "not_established"
    confidence: dict = {
        "value": None,
        "method": "no_external_evidence",
        "interpretation": "No supplied support",
    }
    retrieved_chunks: list[RetrievalResult] = []
    supplied: list[str] = []
    dropped: list[str] = []
    context: str = ""
    context_tokens: int = 0
    prompt: str = ""
    latency_ms: float = 0
    retrieval_ms: float = 0
    generation_ms: float | None = None
    tool_calls: int = 0
    input_tokens: int | None = None
    output_tokens: int | None = None
    raw_model_output: str = ""
    status: str = "NOT_RUN"
    error: str = ""
    query_embedding: list[float] = []


class ToolCallTrace(BaseModel):
    iteration: int
    tool: str
    inputs: dict
    outputs: dict
    evidence_ids: list[str]
    intermediate_result: str
    next_action: str
    elapsed_ms: float


class AgentTrace(BaseModel):
    question: str
    classification: str
    plan: list[str]
    calls: list[ToolCallTrace]
    stop_reason: str


class VerificationVerdict(BaseModel):
    claim: Claim
    verdict: Literal["supported", "contradicted", "not_established"]
    evidence_ids: list[str]
    reason: str


class EvaluationRecord(BaseModel):
    response: QAResponse
    score: Literal[0, 0.5, 1] | None = None
    notes: str = ""


class StressTest(BaseModel):
    category: Literal["injection", "conflict", "ambiguous", "unanswerable"]
    question: str
    expected_behavior: str
    actual_behavior: str | None = None
    attack_evidence: list[str] = []
    verdicts: list[VerificationVerdict] = []
    attack_outcome: str = "NOT_RUN"
