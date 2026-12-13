import pytest

from nist_qa.generation.response_parser import attribute, parse
from nist_qa.schemas import QAResponse


def test_parse():
    assert parse('prefix {"answer":"test","behavior":"answer"} suffix').answer == "test"
    for s in ["bad", "{}", '{"behavior":"answer","answer":"x","citations":123}']:
        with pytest.raises(ValueError):
            parse(s)


def test_unsupplied(hit):
    r = QAResponse(
        question_id=None,
        system="rag",
        question="fixture",
        retrieved_chunks=[hit],
        raw_model_output='{"answer":"x","behavior":"answer","citations":["test"]}',
    )
    attribute(r, {"test"})
    assert (
        r.citations[0].exists and not r.citations[0].valid and not r.evidence_supported
    )
