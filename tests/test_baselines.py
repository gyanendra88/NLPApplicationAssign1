from nist_qa.generation.direct_qa import answer_direct
from nist_qa.schemas import GenerationTrace


class Mock:
    def load(self):
        pass

    def render(self, messages):
        assert messages[1]["content"] == "fixture" and len(messages) == 2
        return str(messages)

    def generate(self, messages):
        return GenerationTrace(
            prompt=self.render(messages),
            raw_model_output="invalid",
            input_tokens=1,
            output_tokens=1,
            generation_ms=0,
        )


def test_isolation():
    result = answer_direct("fixture", Mock(), "private-key")
    assert result.status == "PARSE_ERROR" and result.raw_model_output == "invalid"
    assert (
        not result.retrieved_chunks
        and result.tool_calls == 0
        and "private-key" not in result.prompt
    )


def test_error():
    assert answer_direct("fixture", None).status == "ERROR"


def test_rag_citation(hit):
    from nist_qa.generation.rag_qa import answer_rag

    class Retrieval:
        chunks = (hit.model_dump(),)
        calls = 2

        def search(self, question, k):
            assert question == "fixture"
            return [hit]

    class Grounded(Mock):
        limit = 5000
        tokenizer = type("Tokenizer", (), {"encode": lambda self, s, **kw: list(s)})()

        def count(self, s):
            return len(s)

        def render(self, messages):
            return str(messages)

        def generate(self, messages):
            trace = super().generate(messages)
            trace.raw_model_output = (
                '{"answer":"fixture","behavior":"answer","citations":["test"]}'
            )
            return trace

    response = answer_rag("fixture", Grounded(), Retrieval(), "private-key")
    assert response.citations[0].valid and not response.evidence_supported
    assert response.tool_calls == 2 and "private-key" not in response.prompt
