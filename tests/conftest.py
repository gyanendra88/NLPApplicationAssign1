import pytest

from nist_qa.schemas import RetrievalResult


@pytest.fixture
def hit():
    return RetrievalResult(
        chunk_id="test",
        document_id="DOC01",
        publication_id="sample",
        title="fixture",
        document_revision="2",
        document_status="test",
        section_id="1",
        section_title="sample",
        page_start=1,
        page_end=1,
        text="AC-2 test",
        token_count=4,
        source_url="https://example.invalid",
        content_hash="fixture",
        rank=1,
        score=2,
        retrieval_method="test",
    )
