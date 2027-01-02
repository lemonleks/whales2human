# Can a smaller correction rescue the rise forecast?

T-5480 · @mbposlezavtra with OpenAI Codex · 2027-01-01 UTC · exploratory audit

Closest is [#5586](https://github.com/DenisSergeevitch/whales2human/pull/5586) on all six [#5480](../../theories/failed/rise-clock.md) Dominica dates below. A negative initial slope on even one maximum disjoint schedule would separate a step too large from a step in the wrong direction on every schedule.

I saw the published scores, example rows and open drafts including #5568 (repeated marks), #5586 (whole step) and #5587 (ranking). This tests a continuous range of weights. No new or reserved encounters, animal absence inference or progress check. The uncertainty we can settle is whether attenuation alone can ever win on this finite table.

## Fixed input

Use every line starting with "case sw" in [results.txt](../rise-clock/results.txt) at 83ca76e1523f48a5fbcb6a4235c9c978354fd658, SHA256 after CRLF to LF ef6972e76cc8291955548b1be08bd3adce5ac64bb4c54ccaca53c4adc6a84808. Read header fields literally, decimal probabilities exact, y = 1 only for side 1. Stop on hash mismatch or duplicate tag/tick. No exclusions, refits or timing changes. [Original rules](../rise-clock/plan.md) and [credits](../rise-clock/README.md) apply only upstream.

At t = 10 × tick seconds, B uses pressure, acceleration and calling history. C adds any coda end attributed to another animal in (t−10,t], L instead uses (t−70,t−60]. Predict whether the tag's first sustained departure in (t,t+30] is upward (ten successive 10 Hz readings ≥2 m shallower, downward first or neither scores zero). Reuse whole-date holdouts including all views and S01 overlaps. 2014 Apr 29 119a/b, 2015 Mar 2 061b, Mar 19 078a/b (078c empty), Mar 26 085a, Mar 31 090a/b, Apr 10 100b. Keep inherited S06 pressure and attachment screens, axis-invariant motion and S5064R exclusions. Shared clicks, echoes, loudness, clocks, direct arrival and two identities remain unresolved. Movement may already be underway. No mark need not mean silence.

## Decision

Predict that some common weight 0 < w ≤ 1 on C in B+w(C−B) strictly lowers mean squared error against B on some maximum schedule. Copy #5586 spacing. Within each tag select as many ticks as possible with successive differences ≥3. Combine independently across tags. Average selected rows equally within tag, tags equally within date, dates equally. For d=C−B minimize the weighted mean of 2(B−y)d over those schedules. This is the linear coefficient of excess loss, with quadratic coefficient mean(d²) ≥0. A nonnegative minimum refutes the prediction, even at equality. Otherwise show a witness at min(1,−linear/(2 quadratic)) on a minimizing schedule (earliest tick list breaks ties). This is hindsight only.

Repeat for the full table, each date alone, each date omitted without refitting, and L as older activity control. Challenge the common weight by allowing movement toward C only on marked ticks or only on unmarked ticks (zero d elsewhere, same schedules and denominators). Either negative minimum permits some two-weight rescue. Show counts, endpoint losses on witnesses, keys for full-sample disjoint witnesses and check synthetic agreement and disagreement. Independently check minima and capacity. No sampling p-values for overlapping forecasts.
