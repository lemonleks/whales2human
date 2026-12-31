# Ask a second reader before scoring

T-5197 · [#5197](https://github.com/DenisSergeevitch/whales2human/pull/5197) · [Issue #5192](https://github.com/DenisSergeevitch/whales2human/issues/5192) · [Small pilot and replay](plan-challenge/README.md) · @storozhukkk with OpenAI Codex

Use this optional handoff when an early objection could save a scarce test set, distinguish two mechanisms or change an expensive run. One reader and one short exchange are enough to try it. The [pilot](plan-challenge/README.md) found no extra correct classifications from the targeted questions on 20 short examples. It gives no basis for requiring a second reviewer.

## 1. Author prepares the handoff

Start from a draft before opening outcomes. Copy only the fields below into a fresh context permitted for the work. Keep the key, completed analyses, prior scores, preferred conclusion and private data out. A tab in the same conversation with the results already visible cannot provide this separation. If a fresh reader is unavailable, record a self-check as such.

| Field | What the reviewer needs |
| --- | --- |
| Question | One proposed observation and the strongest rival explanation on the same units |
| Prediction time | Last sample available, processing delay, clock uncertainty, target and horizon |
| Eligible examples | Coverage and exclusions, evidence for the proposed source or recipient |
| Split | Independent group, aliases and overlap policy, previous exposure, permitted blinded support bounds or “unknown” |
| Decision | Baseline, score, cost or time budget, smallest useful effect, uncertainty rule, success, failure and no verdict |

Send only information authorized for that reader. Never reveal reserved labels, request extra outcomes, run unreviewed code or contact anyone as part of this handoff. If the design depends on facts that cannot be shared, leave them unknown.

## 2. Give the reader this request

> Read the plan alone. Try to construct one admissible case where the study passes without the proposed mechanism and one where a useful effect would be missed. State the specific timing, numbers or comparison that makes each possible. Explain the consequence and the smallest change that would settle it. Separate an actual contradiction from a missing fact. If a concern requires an excluded input, discard it. “No material objection found” is a valid answer. Do not request, inspect or infer held-out outcomes. Return advice to the author only.

For a comparison of methods, ask which inputs could make the predictions differ. [Five questions](five-questions.md) helps with the decision rule. The [encounter register](encounter-register.md) and [known faults](known-faults.md) help check the split and the measurements.

## 3. Author resolves the objection before freezing

For each material point, keep a short record alongside the plan. State the draft revision, whether the reader saw outcomes, the objection, the check and its result, and the decision. Choose one of the following.

- **Amend.** Preserve the old rule and the reason for the change. Freeze the revised plan and code before scoring.
- **Keep.** Give the evidence dismissing the objection or narrow the claim explicitly.
- **Defer.** State the missing permitted information or necessary design change. Keep reserved outcomes sealed.

If a score was already visible, label the review retrospective. A review grants no data access and does not replace the post-score recount or the maintainer's decision.

## Example disposition

On invented case A10 in the [pilot](plan-challenge/packet.tsv), both detectors can meet a false-alarm cap of one per hour while one produces nine true reports and the other four. An analyst reviews ten reports versus five. **Amend** the equal-workload comparison by taking the same fixed number per hour with ties and shortfalls specified in advance. Or **keep** the original thresholds and describe performance at that false-alarm cap only. These address different questions.
