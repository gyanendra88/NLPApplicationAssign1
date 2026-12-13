import csv

from ..config import CH, CTRL, check, rows
from ..schemas import EvidenceChunk


def search_controls(keyword):
    with CTRL.open(encoding="utf8", newline="") as f:
        return [
            r
            for r in csv.DictReader(f)
            if keyword.casefold() in " ".join(r.values()).casefold()
        ]


def lookup_control(control_id):
    return [
        r for r in search_controls(control_id) if r["control_id"] == control_id.upper()
    ]


def list_controls_by_family(family):
    return [r for r in search_controls(family) if r["control_family"] == family.upper()]


class ControlLookup:
    def lookup(self, control_id):
        records = lookup_control(control_id)
        check(
            all(r["review"] == "validated" for r in records),
            "Review control rows first",
        )
        return [
            EvidenceChunk(**c)
            for c in rows(CH)
            if c["document_id"] == "DOC05"
            and any(
                int(r["page_start"]) <= c["page_start"] <= int(r["page_end"])
                for r in records
            )
            and (
                c["section_id"] == control_id.upper() or control_id.upper() in c["text"]
            )
        ]
