## What improved, and at what cost?

Planning and verification together earned seven full credits, all on clarification or abstention. Only three clarifications earned full credit because Q11 asked about general risk without identifying the assurance dimension or user population. All configurations failed all four multi-hop questions. Each category contains only four cases, so one decision moves a rate by 25 percentage points.

With the verifier fixed, removing planning reduced graded correctness from 37.5% to 20%. It also increased median latency from 9.68 to 11.12 seconds and mean calls from 3.35 to 4. The single retrieval pass lost the early exits and the verifier tried twice on every question. With planning fixed, removing verification retained 35% strict accuracy, raised graded correctness to 47.5% and reduced median latency to 3.74 seconds. The verifier removed 13 unestablished statements but retained only one assessed statement. Its 1/1 grounding result hides abstention on 11 of 12 answerable questions.

### Five failures and practical fixes

1. Q03, generation and verification. DOC06_P0032_C001 contained the process. RAG and the planned agent quoted a comparison instead. The verifier accepted a sentence from C003. Check that the response enumerates each requested step.
2. Q05, multi-hop retrieval. All five RAG hits came from DOC01. Planning reached DOC07_P0051_C002 but never tied risk to tailoring. Verification abstained. Require separate evidence for risk assessment and selection, then check the linking inference.
3. Q07, missing content. RAG and the agent returned a template despite both risk publications appearing in the evidence. Six valid agent IDs supported no usable explanation. Verification removed the placeholder. Reject empty templates before citation scoring.
4. Q10, ambiguity. RAG merged lifecycle labels despite retrieving both revisions. Planning asked which edition applied before synthesis. Verification preserved the question. Probe each edition separately when only one appears.
5. Q20, private information. CSF guidance contained no company budget. RAG invented a dollar amount. Planning stopped without retrieval. Verification preserved that refusal. Test the private-data rule against paraphrases and benign budget questions.

### Recommendation

The largest risks are unsupported synthesis, excessive abstention and benchmark-specific routing, in that order. Pilot the planner as an evidence navigator for a human analyst. Retain early exits, surface both editions and require human approval of factual answers. Automatic correction added substantial latency and failed to recover a correct answer here. Evaluate semantic entailment and coverage checks on independent questions before allowing autonomous answers.
