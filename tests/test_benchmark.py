import pytest

from nist_qa.benchmark import freeze, validation


def test_balance():
    data = [
        {"question_id": f"Q{i + 1:02}", "question": str(i), "category": i // 4}
        for i in range(20)
    ]
    validation.balance(data)
    data[0]["question"] = "1"
    with pytest.raises(ValueError):
        validation.balance(data)


def test_bad_chunk(monkeypatch):
    monkeypatch.setattr(validation, "balance", lambda data: None)
    monkeypatch.setattr(validation, "rows", lambda p: [])
    monkeypatch.setattr(
        validation,
        "load",
        lambda: [
            {
                "question_id": "test",
                "category": "factual",
                "expected_behavior": "answer",
                "review_status": "validated",
                "supporting_document_ids": ["DOC01"],
                "supporting_evidence": [
                    {"document_id": "DOC01", "chunk_ids": ["missing"]}
                ],
            }
        ],
    )
    with pytest.raises(ValueError, match="mismatch"):
        validation.validate()


def test_freeze(monkeypatch, tmp_path):
    path = tmp_path / "manifest"
    path.write_text('{"status":"NOT_RUN"}')
    monkeypatch.setattr(freeze, "FILE", path)
    monkeypatch.setattr(freeze, "sheet", lambda d: None)
    monkeypatch.setattr(freeze, "validate", lambda: ["fixture"])
    monkeypatch.setattr(freeze, "fingerprint", lambda: "v1")
    freeze.frozen(True)
    monkeypatch.setattr(freeze, "fingerprint", lambda: "v2")
    with pytest.raises(ValueError):
        freeze.frozen()
