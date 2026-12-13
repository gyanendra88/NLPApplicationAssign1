import csv
import json
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from ..config import P, read

Text = Annotated[str, Field(min_length=1)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True)


class Evidence(Strict):
    document_id: Text
    publication_revision: Text
    section_id: Text
    section_title: Text
    page_start: int
    page_end: int
    chunk_ids: list[Text] = Field(min_length=1)
    supporting_excerpt: Text
    source_url: Text


class Question(Strict):
    question_id: Text
    category: Literal["factual", "multi_hop", "ambiguity", "conflict", "unanswerable"]
    question: Text
    expected_behavior: Literal["answer", "clarify", "abstain"]
    gold_answer: Text
    required_answer_elements: list[Text] = Field(min_length=1)
    acceptable_alternatives: list[Text]
    prohibited_claims: list[Text]
    supporting_document_ids: list[Text]
    supporting_evidence: list[Evidence]
    reasoning_hops: list[Text]
    rationale: Text
    review_status: Literal["pending_human_review", "validated"]


def load():
    return [
        Question.model_validate(x).model_dump()
        for x in json.loads(read(P["benchmark"]))
    ]


def sheet(data):
    with (
        P["benchmark"]
        .with_name("gold_reference.csv")
        .open("w", encoding="utf8", newline="") as f
    ):
        writer = csv.DictWriter(f, fieldnames=list(data[0]))
        writer.writeheader()
        for row in data:
            writer.writerow(
                {k: json.dumps(v) if isinstance(v, list) else v for k, v in row.items()}
            )
