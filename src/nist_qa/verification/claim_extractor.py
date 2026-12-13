from ..schemas import Claim, QAResponse


def extract(response: QAResponse) -> list[Claim]:
    # TODO Audit omitted claims
    raise NotImplementedError("Audit omitted claims")
