import pytest

from nist_qa.schemas import DocumentRecord, QAResponse


def test_invalid():
    with pytest.raises(ValueError):
        DocumentRecord(document_id="bad")
    with pytest.raises(ValueError):
        QAResponse(question_id=None, system="wrong", question="test")
