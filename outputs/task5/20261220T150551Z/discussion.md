## Conclusions and error analysis

The earlier verified system earned 7/20 full credits and 7.5/20 graded points. Revised proposals are 9/20 and 9.5/20. Both gains come from list extraction. Coverage on answerable items rose from 1/12 to 2/12. Old grounding was 1/1 and new grounding is 10/10, drawn from only two lists. The new denominator counts each component. Automated support cannot be compared directly to the reviewed RAG result of 6/29.

The unverified agent regressed from 19/20 to 16/20 structured replies and from 9.5 to 9 graded points. It still retrieved both documents on 4/4 multi-hop questions but covered every gold group on 0/4. A matching publication does not guarantee a useful passage. The separate AU-2 check ran in pilot 20261220T150103Z and contributes no points. The historical comparison uses 20261220T142254Z. The integrated run appears in the first cell. Its median of 4.81 seconds versus the historical estimate of 9.68 seconds includes a different correction policy, so this is not a controlled speedup.

### Cases to review
1. Q01. Qwen produced malformed structure. A targeted search reached the DOC01 glossary, and a deterministic parser recovered the six functions. Check the number of distinct items before accepting generated lists.
2. Q03. A true comparison failed to name any process steps. The revised verifier extracted all four from the already supplied DOC06 passage. The extra retrieval was redundant here. Try a local repair before the first new search.
3. Q05. The CSF passage offered broad vocabulary. Even with DOC07, the answer repeated the premise and omitted tailoring. Rank candidate passages by whether they state a decision criterion.
4. Q06. A better heading match reached IR-4 but the response failed parsing. Reserve a small context slice for the control and validate the output schema while decoding.
5. Q11. The generic scope question missed assurance dimension and user population. The rule returned an early clarification that earned partial credit. Specialize follow-up questions using the published assurance taxonomy.
6. Q20. RAG supplied a fabricated amount. Planned refusal avoided generation. Without planning the verifier also refused, but only after processing an unsupported response. Test the private-data router on public budget guidance before deployment.

### Operational choice
Removing the planner reduced full credits from 9 to 6 and median latency from 4.81 to 3.10 seconds. Removing verification retained 7 full credits, reduced average calls from 3.5 to 2.4 and left median latency near 4.79 seconds. Initial generation averages exclude deterministic exits. Correction timing includes the additional searches. All agent timings exclude model startup.

The main limitations are missing cross-source reasoning, excessive abstention and brittle text matching. For analyst-assisted retrieval, retain early clarification and citation checks, offer extracted lists with their source text and send complex relationships for human review. Avoid autonomous policy advice. Four questions per category cannot establish generalization.
