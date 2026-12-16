from nist_qa.evaluation.metrics import metrics, ratio
from nist_qa.evaluation.retrieval_metrics import coverage


def test_missing():
    assert coverage({"supporting_evidence": []}, []) == {}
    assert ratio(0, 0) is None


def test_review():
    item = {
        "system": "rag",
        "category": "ambiguity",
        "behavior": "clarify",
        "expected_behavior": "clarify",
        "score": 1,
        "status": "OK",
        "latency_ms": 10,
        "citations": [],
    }
    stats = metrics([item, item | {"score": 0, "status": "ERROR"}], [])
    assert stats["strict"] == stats["fallback"] == 0.5 and stats["grounding"] is None
    assert metrics([item | {"score": None}], [])["strict"] is None


def test_claim_audit():
    import pytest
    from nist_qa.evaluation.baseline_evaluation import reviewed_support

    record = {"status": "OK", "citations": [{"chunk_id": "a", "valid": True}]}
    claim = {"text": "fact", "citations": "['a']", "verdict": "supported"}
    complete = {"claims_complete": "yes"}
    assert not reviewed_support(record, {}, [claim])
    assert not reviewed_support(record, complete, [])
    assert reviewed_support(record, complete, [claim])
    with pytest.raises(ValueError):
        reviewed_support(record, complete, [claim | {"citations": "['b']"}])
