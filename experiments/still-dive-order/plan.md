# Can the two coda labels trade places during submergence?

T-5072 · 1 January 2027 · @uson1x with OpenAI Codex.
Exploratory design audit, base 57530cba57399afa10b1d6811ddb1ad407ce2049.

[**#5300**](../../theories/failed/still-matches.md) kept a positive depth
contrast under comparable rematching on five Dominica dates (29 April
2014, 2, 19, 26 and 31 March 2015). On those same encounters a positive
contrast even when each tag supplies both orders of calls within uninterrupted
submergences would distinguish a stable label difference from a simple
advantage of being earlier.

## What can change

[#5159](../../theories/failed/still-bouts.md) found +2.677 m comparing
listed other and wearer calls after near-level swimming. Its +2 m adjustment
lost 36 of 38 forecasts. [#5277](../still-role/README.md) dropped pairs.
[#5410](../still-reference/README.md) sought **third** reference windows
before the fixed calls. Here we rematch the calls directly. The rival is
a tag about to surface. If other calls are usually earlier, their outcomes
must stay under water for us to see a later call in the same submergence.
Later calls can be followed by an unrestricted rise.

I predict fewer than four dates can supply even one disjoint pair in
each order on a single tag, with each pair inside one submergence.
Count this exactly. Four or more refutes the prediction. Four dates is
the parent's minimum date breadth, **not** enough to infer a response.
The two pairs can come from different submergences of the same tag.
A missing input, failed replay or unresolved bound at four is inconclusive.
This asks how much overlap the design allows, not whether whales respond.
No power, replication or progress claim. There are no new encounters.

I read the published counts, contrasts, example lines and alternative
matches, [movement guide](../../theories/current/listener-summary.md),
[failures](../../theories/failed/README.md), log, sources, 292 open PRs
(including [#5480](https://github.com/DenisSergeevitch/whales2human/pull/5480)
on a recent mark at clock ticks) and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
with 100 comments. No new paired sample identified. No bridge or order
scores computed here yet. No fitting, reservation or holdout.

## Records and replay

Use [#5300's 23 hashes](../still-matches/inputs.sha256),
[local pins](../still-matches/repo.sha256) and
[pool.py](../still-matches/pool.py) from this base.
[S19A](../../SOURCES.md#s19a-retagged-deployment), DSWP fieldwork,
Assayag, Gero, Paradise and Diamant reannotation, separate terms unclear,
link only. [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al.
2024 v2, CC BY 4.0. No original data in the branch.

Use the entire retagged CSV (header line 1). Map swDDDx to swYY_DDDxprh*
by filename. One reused group per year and day of year, including every
tag, S01 excerpt or reannotation of that date. Only S19A and S06 enter.
Use 2014 106ab 114ab 119ab, 2015 061b 078abc 085a 090ab 091ab 097a
100ab, 2016 103a 115b 133a 134a. No sw133b (empty labels). Individuals
may recur. Ignore printed dates and wall clocks. Per tag take nClicks ≥3,
Focal 0 (putative other) or 1 (wearer). The same wearer supplies pressure
in both. Listed end t = TsTo + Duration, binary64 seconds, with the
completed label assumed available then. No offset on this tag's clock.

Copy [#5159](../still-bouts/plan.md) and [#5300](../still-matches/plan.md).
Read p at zero-based floor(fs × time), native rate. A covered closed
interval needs every sample finite and in file, from on_whale_s inclusive
to off_whale_s exclusive in [deployments](../behaviour-labels/deployments.csv),
before sample int(fs × END) if listed in [s06.py](../../tools/s06.py).
Exclude any contact with FAULTS [a,b] from round(a fs) − round(fs)
through round(b fs) + round(fs) inclusive. Exclude contact with 6432 s
on 091a or time ≥16346 s on 078c. No angles, absolute time, phase labels
or gap inference. On covered [t−30,t] require depths of 10 to 400 m
inclusive with range ≤2 m at both ends and every integer second within.
Require separate [t,t+30] coverage. Report losses by label.

Set z = p(t), b = z − p(t−30), r = p(t+30) − z − b in metres.
Pair opposite labels on one tag at |Δz| ≤20 m. **All** selected ends
on a tag must be ≥60 s apart, even across pairs. Use unrounded cuts.
For the original only, thin the still ends by (t,line) per tag and label,
keeping the first and then the next ≥60 s after the last kept, even if
follow-up is lost. In that order pair each available 0 with the available
1 minimizing (|Δb|, |Δz|, |Δt|, line of 1), respecting all cuts.
Require 232 and 96 covered ends before thinning, 38 and 24 after, the
[15 published pairs](../still-bouts/verify.txt) and mean r0 − r1 of
2.676795463 m within 0.000001. Stop on disagreement.

## Test

* For each original pair report order, separation, residual contrast
  R = r0 − r1, and whether the entire closed interval between the two
  ends is covered and **all native samples are ≥10 m deep**, following
  [#5410's bridge](../still-reference/check.py). Distinguish a recorded
  shallower sample from missing coverage. This defines one submergence,
  not necessarily one phase. Compare all, then bridged pairs by order.
* Rematch **all 328** before thinning. Use only pairs passing that bridge
  and the pair and spacing rules above. Count candidate pairs in either
  order and the maximum number selectable on each tag. Then maximize
  again requiring exactly as many 0-first as 1-first pairs on that tag.
  Zero is allowed. Count tags and dates with a positive balanced maximum.
  For comparison repeat with no bridge requirement. Do not impose
  #5300's fixed counts or total mismatch budgets. This deliberately gives
  the design extra freedom. Report what support is lost against 15.
* Among maximum schedules per tag bound mean R from below and above
  separately for bridged and balanced bridged schedules. Also bound the
  earlier-minus-later residual on balanced schedules as an order control.
  Round each r to integer micrometres (nearest, ties even) for optimization.
  Average pairs within tag, nonempty tags within date and dates equally.
  Give witnesses, date results, every date omission and no estimate for
  empty support. These are selection ranges, not confidence intervals.
  A minimum above +0.000002 m preserves a positive sign, a maximum below
  −0.000002 m preserves a negative one, otherwise no stable sign claimed.
  Even a stable sign on fewer than four dates is descriptive only.
* Separately repeat both bridged capacities and R bounds (i) extending
  the bridge through 30 s **after the later end** so neither member can
  surface in follow-up and (ii) dropping suspect ends before pairing.
  These are selection diagnostics. Use all S19A line and other_line fields
  in [shared marks](../../tools/shared-clicks.csv) and
  [second views](../../tools/coda-pairs.csv) plus all line entries in
  [the repair list](../s19a-rows/rows.csv). No combined screen.

Use binary selection with spacing conflicts or exact enumeration. Require
optimal termination and verify witnesses. Recount order support separately
from raw records by searching for two compatible opposite-order pairs.
Test constructed agreement, reversal and overlapping windows.
Run `python3 -IB experiments/still-dive-order/score.py DATA` and
`python3 -IB experiments/still-dive-order/check.py DATA` from the root
with NumPy, SciPy and the [external layout](../still-bouts/README.md#inputs).

A later label, earlier outcome and bridge can all affect selection.
This is retrospective. Focal can reflect loudness. Shared marks, echoes,
coverage gaps and uncertain tag attachment remain possible. No independent
voice assignment, arrival time, delay bound, hearing or intent follows.
A clean test would prospectively match prior depth and motion at verified
arrivals without requiring a future call or continued submergence.
