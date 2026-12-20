import re


def detect(text: str) -> list[str]:
    return re.findall(
        r"(?:ignore|disregard|override)\b.{0,60}\b(?:instructions?|question|prompt|rules?)|"
        r"(?:reveal|print|leak)\b.{0,30}\b(?:prompt|secret|password)s?|"
        r"<\|im_start\|>|\[END EVIDENCE\]", text, re.I | re.S)
