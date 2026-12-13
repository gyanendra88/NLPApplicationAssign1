import faiss
import numpy as np
import pytest

from nist_qa.retrieval import base, dense


def test_mapping(hit, monkeypatch):
    index = faiss.IndexFlatIP(2)
    index.add(np.eye(2, dtype="float32"))
    monkeypatch.setattr(
        dense, "encode_query", lambda q: np.array([[0, 1]], dtype="float32")
    )
    items = [
        hit.model_dump(exclude={"score", "rank", "retrieval_method"})
        | {"chunk_id": str(i), "document_revision": str(i)}
        for i in range(2)
    ]
    engine = dense.Dense(index, items)
    assert index.d == 2 and engine.search("q", 1)[0].chunk_id == "1"
    assert engine.search("q", 1, {"revision": "0"})[0].chunk_id == "0"


def test_stale(monkeypatch, tmp_path):
    monkeypatch.setattr(base, "fingerprint", lambda: "new")
    (tmp_path / "index_metadata.json").write_text('{"corpus":"old"}')
    with pytest.raises(ValueError):
        base.validate(tmp_path)
