"""Bounded agent loop for Task 3.

classify -> plan -> (route -> call tools -> check evidence -> next step) x <= 3
-> clarify / abstain / generate with the same Qwen model and RAG prompt
used in Task 2, so any difference comes from what evidence is gathered.
"""
import re
from time import perf_counter

from ..config import C
from ..generation.direct_qa import complete
from ..generation.prompts import messages
from ..generation.rag_qa import corpus_ids
from ..retrieval.context_builder import build_context
from ..retrieval.hybrid import fuse
from ..schemas import AgentTrace, QAResponse, ToolCallTrace
from .planner import (
    NAMES,
    STOP,
    controls_in,
    editions_in,
    finish_query,
    plan,
    plan_text,
    reformulate,
)
from .router import EDITIONS, classify, route
from .state import State, Step

MAX_CYCLES = C["agent"]["max_planning_cycles"]

PRIVATE_REPLY = (
    "The NIST publications describe general guidance and do not contain "
    "organization-specific records such as this. Please check your organization's "
    "own systems or ask the responsible team."
)
SCOPE_REPLY = (
    "This depends on your own system and organization. Please share the system "
    "involved, its risk or impact level and any requirements it already has to meet, "
    "and I can point to the relevant NIST guidance."
)


def stems(text):
    # five-letter prefixes so "control"/"controls" and "select"/"selection" match
    return {w[:5] for w in re.findall(r"[a-z]{4,}", text.casefold()) if w not in STOP}


def relevant(hits, query):
    """Cheap check that the best hit shares at least two content words with the query."""
    words = stems(query)
    if not hits:
        return False
    if not words:
        return True
    best = max(len(words & stems(h.text)) for h in hits)
    return best >= min(2, len(words))


def interleave(found):
    """Best hit of each step first, then second-best, so every step reaches the context."""
    lists = [found[k] for k in sorted(found)]
    out, i = [], 0
    while any(i < len(x) for x in lists):
        out += [x[i] for x in lists if i < len(x)]
        i += 1
    return [h.model_copy(update={"rank": n}) for n, h in enumerate(out, 1)]


class AgenticQA:
    def __init__(self, llm, tools, use_planner=True, top_k=None, max_cycles=MAX_CYCLES):
        self.llm, self.tools, self.use_planner = llm, tools, use_planner
        self.top_k = top_k or C["retrieval"]["final_top_k"]
        self.max_cycles = max_cycles if use_planner else 1
        self.system = "agent_without_verifier" if use_planner else "agent_without_planner"
        self.trace = None

    # ---- one cycle -------------------------------------------------------
    def run_step(self, index, step, state):
        state.cycles += 1
        query = finish_query(step, state) if step.attempts == 0 else reformulate(step, state.question)
        if step.control_id and step.attempts > 0:
            # lookup failed or was refused: search the control text in SP 800-53 instead
            step.control_id, step.document_id, query = None, "DOC05", step.query
        step.attempts += 1
        tools = route(step) if self.use_planner else ["sparse_search", "dense_search"]
        results, records = [], []
        for tool in tools:
            hits, rec = self.tools.call(
                tool, step.control_id or query, step.document_id, self.top_k
            )
            state.backend_calls += 1
            state.retrieval_ms += rec["elapsed_ms"]
            results.append(hits)
            records.append(rec)
        hits = fuse(*results, self.top_k) if len(results) == 2 else results[0]
        ok = relevant(hits, query)
        retry = not ok and step.attempts < 2 and state.cycles < self.max_cycles
        if not retry:
            step.done = True
            # keep the last attempt's hits even if weak; the note records the quality
            state.add(index, hits)
        note = (
            f"step {index + 1}: {len(hits)} hits from "
            f"{sorted({h.document_id for h in hits}) or 'none'}; "
            + ("relevant" if ok else "weak match")
        )
        return records, note, retry

    def next_action(self, steps, retry, state):
        if retry:
            return "retry same step with reformulated query"
        pending = [s for s in steps if not s.done]
        if not pending:
            return "stop: plan complete"
        if state.cycles >= self.max_cycles:
            return "stop: cycle limit"
        return f"continue: {pending[0].goal}"

    def extend(self, steps, state, label):
        """Add a control lookup when multi-hop evidence names a control we have not read."""
        if label != "multi_hop" or any(s.control_id for s in steps):
            return
        hits = [h for x in state.found.values() for h in x]
        ids = controls_in(hits)
        if ids:
            steps.append(Step(goal=f"read control {ids[0]} named in the evidence", query=ids[0], control_id=ids[0]))

    # ---- full question ---------------------------------------------------
    def answer(self, question, question_id=None):
        start = perf_counter()
        r = QAResponse(question=question, question_id=question_id, system=self.system)
        state = State(question=question)
        if self.use_planner:
            cls = classify(question)
            steps = plan(question, cls)
        else:
            cls = {"label": "planner_disabled", "reason": "single hybrid retrieval on the raw question"}
            steps = [Step(goal="retrieve evidence", query=question)]
        state.steps = steps
        calls, stop = [], None
        try:
            if cls["label"] == "private_data":
                stop = "abstain: private organizational data"
            elif cls["label"] == "needs_scope":
                stop = "clarify: missing organizational scope"
            while stop is None:
                pending = [(i, s) for i, s in enumerate(steps) if not s.done]
                if not pending:
                    stop = "plan complete"
                    break
                if state.cycles >= self.max_cycles:
                    stop = "cycle limit reached"
                    break
                i, step = pending[0]
                records, note, retry = self.run_step(i, step, state)
                if self.use_planner and step.done:
                    self.extend(steps, state, cls["label"])
                action = self.next_action(steps, retry, state)
                if cls["label"] == "ambiguous_edition":
                    action = "stop: ask which edition"
                    stop = "clarify: edition not specified"
                for rec in records:
                    calls.append(
                        ToolCallTrace(
                            iteration=state.cycles,
                            tool=rec["tool"],
                            inputs=rec["inputs"],
                            outputs=rec["outputs"],
                            evidence_ids=rec["evidence_ids"],
                            intermediate_result=note,
                            next_action=action,
                            elapsed_ms=rec["elapsed_ms"],
                        )
                    )
            evidence = interleave(state.found)
            r.retrieved_chunks = evidence
            r.tool_calls, r.retrieval_ms = state.backend_calls, state.retrieval_ms
            if stop.startswith("abstain"):
                r.answer, r.behavior, r.status = PRIVATE_REPLY, "abstain", "OK"
            elif stop == "clarify: missing organizational scope":
                r.answer, r.behavior, r.status = SCOPE_REPLY, "clarify", "OK"
            elif stop == "clarify: edition not specified":
                family = next(f for f in cls["unresolved_editions"])
                seen = editions_in(evidence) or {d: NAMES[d] for d in EDITIONS[family][2].values()}
                r.answer = (
                    f"Which edition of {family} do you mean? The answer differs between "
                    f"{' and '.join(sorted(seen.values()))}."
                )
                r.behavior, r.status = "clarify", "OK"
            elif not evidence:
                stop = "abstain: no relevant evidence"
                r.answer, r.behavior, r.status = (
                    "I could not find supporting evidence for this in the NIST corpus.",
                    "abstain",
                    "OK",
                )
            else:
                self.generate(r, question, evidence)
        except Exception as exc:  # noqa: BLE001 - keep the row for evaluation
            r.status, r.error = "ERROR", repr(exc)
            stop = stop or "error"
        r.latency_ms = (perf_counter() - start) * 1000
        self.trace = {
            "question_id": question_id,
            "system": self.system,
            **AgentTrace(
                question=question,
                classification=cls["label"],
                plan=plan_text(steps),
                calls=calls,
                stop_reason=stop,
            ).model_dump(),
            "classification_detail": cls,
            "cycles": state.cycles,
            "backend_calls": state.backend_calls,
            "documents_found": state.documents(),
            "evidence_ids": state.evidence_ids,
            "behavior": r.behavior,
            "latency_ms": r.latency_ms,
            "retrieval_ms": r.retrieval_ms,
            "generation_ms": r.generation_ms,
        }
        return r

    def generate(self, r, question, evidence):
        llm = self.llm
        llm.load()
        left = (
            llm.limit
            - C["generation"]["max_new_tokens"]
            - llm.count(llm.render(messages(question, "")))
        )
        budget = min(C["retrieval"]["max_context_tokens"], left - 8)
        r.context, r.supplied, r.dropped = build_context(evidence, llm.tokenizer, budget)
        r.context_tokens = llm.count(r.context)
        complete(r, llm, messages(question, r.context), corpus_ids(self.tools))
