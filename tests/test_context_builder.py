from nist_qa.retrieval.context_builder import build_context


class Tok:
    def encode(self, text, **kwargs):
        return list(text)


def test_context(hit):
    text, ids, dropped = build_context([hit, hit], Tok(), 1000)
    assert ids == dropped == ["test"] and hit.text in text
    assert not build_context([hit], Tok(), 2)[0]
