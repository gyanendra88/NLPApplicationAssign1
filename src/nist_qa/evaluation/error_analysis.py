from ..schemas import EvaluationRecord


def analyse(records: list[EvaluationRecord]) -> list[dict]:
    return [dict(system=x.response.system,question_id=x.response.question_id,
                 answer=x.response.answer or x.response.status,score=x.score,
                 evidence=x.response.supplied,reason=x.notes)
            for x in records if x.score is not None and x.score < 1]
