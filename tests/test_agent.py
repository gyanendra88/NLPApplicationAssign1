"""Task 3 agent tests. Mock backends only; no model or index is loaded."""
import pytest

from nist_qa.agent.agent_loop import AgenticQA
from nist_qa.agent.planner import finish_query, key_terms, plan
from nist_qa.agent.router import classify, route
from nist_qa.agent.state import State, Step
from nist_qa.agent.tools import Toolbox
from nist_qa.schemas import EvidenceChunk, GenerationTrace


def chunk(cid, doc, text):
    return dict(
        chunk_id=cid, document_id=doc, publication_id="p", title="t",
        document_revision="r", document_status="s", section_id="1",
        section_title="x", page_start=1, page_end=1, text=text, token_count=5,
        source_url="https://example.invalid", content_hash="h",
    )


CORPUS = [
    chunk("A1", "DOC01", "Risk assessment outcomes help prioritize cybersecurity risk and tailor responses."),
    chunk("A2", "DOC01", "Organizational profiles describe current and target outcomes."),
    chunk("B1", "DOC07", "The Select step chooses and tailors controls based on prioritized risk. See AC-2."),
    chunk("B2", "DOC07", "The Prepare step establishes context and priorities."),
    chunk("C1", "DOC05", "AC-2 Account Management: define and manage system accounts."),
]


class FakeSearch:
    """Keyword-overlap search over CORPUS, honouring document filters."""

    chunks = CORPUS

    def __init__(self):
        self.queries = []

    def search(self, query, top_k=5, filters=None):
        from nist_qa.schemas import RetrievalResult

        self.queries.append((query, filters))
        words = set(query.casefold().split())
        scored = []
        for c in CORPUS:
            if filters and c["document_id"] != filters["document_id"]:
                continue
            score = len(words & set(c["text"].casefold().replace(".", "").split()))
            if score:
                scored.append((score, c))
        scored.sort(key=lambda x: -x[0])
        return [
            RetrievalResult(**c, rank=i, score=s, retrieval_method="fake")
            for i, (s, c) in enumerate(scored[:top_k], 1)
        ]


class FakeLookup:
    def lookup(self, control_id):
        if control_id != "AC-2":
            raise ValueError("Review control rows first")
        return [EvidenceChunk(**CORPUS[4])]


class FakeLLM:
    limit = 32768
    tokenizer = type("Tok", (), {"encode": lambda self, s, **kw: s.split()})()

    def load(self):
        return self

    def render(self, messages):
        return str(messages)

    def count(self, text):
        return len(text.split())

    def generate(self, messages):
        cited = [c["chunk_id"] for c in CORPUS if c["chunk_id"] in messages[1]["content"]]
        return GenerationTrace(
            prompt=str(messages),
            raw_model_output='{"behavior":"answer","answer":"ok","citations":["%s"]}' % cited[0],
            input_tokens=1, output_tokens=1, generation_ms=1,
        )


@pytest.fixture
def agent():
    tools = Toolbox(FakeSearch(), FakeSearch(), FakeLookup())
    return AgenticQA(FakeLLM(), tools)


# --- classification uses wording, not benchmark labels -----------------------
@pytest.mark.parametrize(
    "question,label",
    [
        ("How does SP 800-30 feed into the RMF Prepare step?", "multi_hop"),
        ("Summarise control IA-5 in SP 800-53 Rev. 5", "control_lookup"),
        ("What does the Cybersecurity Framework say about supply chains?", "ambiguous_edition"),
        ("Did SP 800-61 Rev. 3 change the lifecycle from Rev. 2?", "edition_comparison"),
        ("Which authenticator should our staff portal require?", "needs_scope"),
        ("What is the password for our VPN?", "private_data"),
        ("What is defense in depth?", "open"),
    ],
)
def test_classify_paraphrases(question, label):
    assert classify(question)["label"] == label


def test_route():
    assert route(Step(goal="g", query="AC-2", control_id="AC-2")) == ["control_lookup"]
    assert route(Step(goal="g", query="AC-2 account")) == ["sparse_search"]
    assert route(Step(goal="g", query="how do risk outcomes inform control selection")) == [
        "sparse_search", "dense_search"]


def test_dependent_query_uses_earlier_evidence():
    q = "How can CSF 2.0 risk assessment outcomes inform the RMF?"
    steps = plan(q, classify(q))
    assert [s.document_id for s in steps] == ["DOC01", "DOC07"] and steps[1].depends_on == 0
    state = State(question=q)
    assert finish_query(steps[1], state) == q  # nothing found yet
    from nist_qa.schemas import RetrievalResult
    state.add(0, [RetrievalResult(**CORPUS[0], rank=1, score=1, retrieval_method="x")])
    extra = finish_query(steps[1], state)[len(q):].split()
    assert extra and set(extra) <= set(key_terms(state.found[0], q))
    assert "prioritize" in extra


def test_multi_hop_trace(agent):
    r = agent.answer("How can CSF 2.0 risk assessment outcomes inform control selection in the RMF?", "X")
    t = agent.trace
    assert t["classification"] == "multi_hop" and t["cycles"] <= 3
    assert {"DOC01", "DOC07"} <= set(t["documents_found"])
    # AC-2 appeared in the RMF evidence, so a lookup step was added
    assert any(c["tool"] == "control_lookup" for c in t["calls"])
    assert r.status == "OK" and r.tool_calls == t["backend_calls"] == len(t["calls"])
    assert "X" not in r.prompt


def test_cycle_bound(agent):
    agent.answer("Compare SP 800-61 Rev. 2 and Rev. 3 and SP 800-53 and RMF and CSF 2.0 guidance")
    assert agent.trace["cycles"] <= 3


def test_refused_lookup_falls_back(agent):
    agent.answer("Explain control IR-9 in SP 800-53")
    tools = [c["tool"] for c in agent.trace["calls"]]
    assert tools[0] == "control_lookup" and "sparse_search" in tools[1:]
    assert "Review control rows first" in agent.trace["calls"][0]["outputs"]["error"]


def test_private_and_scope_skip_tools(agent):
    r = agent.answer("Which specific employee caused our last outage?")
    assert r.behavior == "abstain" and r.tool_calls == 0
    r = agent.answer("Which controls should our payroll system implement?")
    assert r.behavior == "clarify" and r.tool_calls == 0


def test_ambiguous_edition_clarifies_after_probe(agent):
    r = agent.answer("What does the Cybersecurity Framework say about risk outcomes?")
    assert r.behavior == "clarify" and r.tool_calls > 0 and "CSF 2.0" in r.answer


def test_planner_disabled_single_cycle():
    tools = Toolbox(FakeSearch(), FakeSearch(), FakeLookup())
    agent = AgenticQA(FakeLLM(), tools, use_planner=False)
    r = agent.answer("How can CSF 2.0 risk assessment outcomes inform control selection in the RMF?")
    assert agent.trace["cycles"] == 1 and r.tool_calls == 2
    assert r.system == "agent_without_planner"


def test_control_ids_ignore_csf_codes():
    from nist_qa.agent.planner import controls_in
    from nist_qa.schemas import RetrievalResult

    hit = RetrievalResult(**chunk("Z", "DOC03", "See ID.IM-04, RS.MA-01 and IR-4."), rank=1, score=1,
                          retrieval_method="x")
    assert controls_in([hit]) == ["IR-4"]
