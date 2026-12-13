from nist_qa.config import ROOT, C, P


def test_paths():
    assert all(p.is_relative_to(ROOT) for p in P.values())
    assert C["agent"]["max_planning_cycles"] == 3
