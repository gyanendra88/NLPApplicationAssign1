from ..schemas import Claim, EvidenceChunk, VerificationVerdict


class ClaimVerifier:
    def verify(
        self, claims: list[Claim], evidence: list[EvidenceChunk]
    ) -> list[VerificationVerdict]:
        # TODO Check scope and support independently
        raise NotImplementedError("Check scope and support independently")
