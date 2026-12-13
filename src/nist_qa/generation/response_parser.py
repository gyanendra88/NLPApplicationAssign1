import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from ..schemas import Claim, EvidenceCitation


class Payload(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", str_strip_whitespace=True)
    behavior: Literal["answer", "abstain", "clarify"]
    answer: str = Field(min_length=1)
    claims: list[Claim] = []
    citations: list[str] = []


def parse(raw):
    obj, _ = json.JSONDecoder().raw_decode(raw[raw.index("{") :])
    return Payload.model_validate(obj)


def attribute(r, corpus=None):
    try:
        out = parse(r.raw_model_output)
    except ValueError as exc:
        r.status = "PARSE_ERROR"
        r.error = str(exc)
        return
    r.answer, r.behavior, r.claims = out.answer, out.behavior, out.claims
    ids = list(
        dict.fromkeys(out.citations + [x for c in out.claims for x in c.citations])
    )
    supplied = {h.chunk_id: h for h in r.retrieved_chunks if h.chunk_id in r.supplied}
    for cid in ids:
        exists = cid in corpus if corpus is not None else None
        valid = bool(exists and cid in supplied)
        r.citations.append(
            EvidenceCitation(
                chunk_id=cid,
                exists=exists,
                valid=valid,
                evidence=supplied[cid] if valid else None,
            )
        )
    if corpus is not None:
        state = (
            "citation_missing"
            if not ids
            else "evidence_candidate"
            if all(x.valid for x in r.citations)
            else "citation_invalid"
        )
        r.confidence = {
            "method": state,
            "value": None,
            "interpretation": "Context membership only. Semantic support requires review.",
        }
    r.status = "OK"
