from ..schemas import QAResponse


def ablate(system: str, questions: list[str]) -> list[QAResponse]:
    # TODO Disable planner or verifier separately
    raise NotImplementedError("Disable planner or verifier separately")
