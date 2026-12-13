from nist_qa.corpus.chunk import chunks


class Tokenizer:
    def num_special_tokens_to_add(self, pair):
        return 2

    def __call__(self, text, **kwargs):
        return {"offset_mapping": [(i, i + 1) for i in range(len(text))]}

    def encode(self, text):
        return list(text) + [0, 0]


def test_boundaries(hit):
    doc = hit.model_dump() | {"revision": "2"}
    parts = [
        {
            "document_id": "DOC01",
            "page_start": 1,
            "page_end": 1,
            "section_id": x,
            "section_title": x,
            "text": x * 440,
        }
        for x in "ab"
    ]
    data = list(chunks(parts, doc, Tokenizer()))
    assert data == list(chunks(parts, doc, Tokenizer()))
    assert len({x["chunk_id"] for x in data}) == len(data)
    assert all(
        x["token_count"] <= 220 and set(x["text"]) == {x["section_id"]} for x in data
    )
