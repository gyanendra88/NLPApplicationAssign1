from ..schemas import QAResponse


class AgenticQA:
    def answer(self, question: str, question_id: str | None = None) -> QAResponse:
        # TODO Stop after three cycles and record AgentTrace
        raise NotImplementedError("Stop after three cycles and record AgentTrace")
