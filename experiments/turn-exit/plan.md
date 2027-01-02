# T01 · Does the fast opening come at the end of the exchange?

1 January 2027 · @IG-SSP with OpenAI Codex · exploratory audit, fixed before joining the rows.
Codex chose the contrast, will implement it and independently recount the positive cases.
[T01 guide](../../theories/current/dive-intention.md) · [W02](../../discoveries/dive.md).

**Two different endings.** A tagged caller can stay down while the exchange continues.
A single last answer would fit a closing pair. If these fast openings instead mark
a point of no further exchange, another role should be less likely to re-enter
after them than its recent activity suggests. Even allowing one answer, a further
return by the original role would put the opening *inside* the marked sequence.
A shared descent and ongoing cadence could produce all these turns without a response.

Closest work: [T-325](../../theories/failed/paired-stay.md) studies another tag's long
stay on overlapping 119, 078 and 090 days, [T-1661](../../theories/failed/closing-word.md)
and [T-1607](../../theories/failed/last-word.md) study endings on reused Dominica data.
On the original W02 trips we instead ask whether positive alternating marks **continue
across the supposed ending while the caller stays down**. This does not retest a
two-second pause, a joint start or an absence of response. No progress check is at stake.

## Fixed sample and clocks

Use all 45 [W02 decisions](../dive-events.csv) as a retrospective index, not a way
of selecting future trials. I saw W02 scores, date/tag counts, the studies above,
source schemas, fault inventory, issue [1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and open PRs, not the continuation counts. No fitting or reserved dates. The seven
development groups are 2014-04-16 (106a/b), 04-24 (114b), 04-29 (119a/b),
2015-03-02 (061b), 03-19 (078a/b/c), 03-26 (085a), 03-31 (090a/b).
Keep all tags, excerpts, spellings and S19A reannotations together by day.
No other dates, partial dates or inferred independent whales. Count one decision per
indexed excursion, never a second observation for another microphone.

Use [S01](../../SOURCES.md#s01-dominica-dialogues) pinned dialogues and the twelve
[S06](../../SOURCES.md#s06-depth-and-posture) v2 pressure files named by these tags.
Verify against [inputs](../inputs.sha256). Reconstruct the frozen W02 bits with
[dive.py](../dive.py): the fifth click is first onset plus ICI1–4, fast means
strictly under 0.5 s, descending means at least 0.9 m/s from 6 to 1 s before
onset. Depth at click five exceeds 10 m. Away means no 5 continuous seconds
at or above the 10 m level starting in the next 1,200 s. Keep the published bits
even when the stricter checks below abstain. No mixing with the other six spent days.

## What counts

* Header is line 1. Use the first six REC characters as deployment, TsTo in
  file seconds, sum the first nClicks−1 ICIs from the onset for the last click.
  Compare integer microseconds (round each input to nearest, ties to even).
  A = local Whale 1. B = any other label on that recorder, never a named recipient.
  Keep separate tags separate. No clock transfer for this count.
* At A's fifth click **t**, predict whether any B starts in **(t,t+10 s]**.
  Count one or zero listed starts, including overlaps with later A clicks.
  History predicts yes exactly when B started in **[A onset−10 s,A onset)**.
  These ten seconds allow several turns without extending to a minute-long lull.
  The closing rule changes just those yes predictions to no for fast openings.
  It cannot use subsequent A clicks, later depth, or future assignments to choose.
  Report all 45, including pre-existing overlaps (a B beginning before or at t
  and still in progress at t), multiplicities, date totals, raw wins, losses and ties.
  This scores catalogue marks. A zero is unobserved, never confirmed silence.
* Score = fraction correct, closing minus history, averaged equally over dates.
  A useful warning must gain at least 0.05 (one in twenty), stay positive deleting
  each date, and beat a negative control: repeat both forecasts with both endpoints
  of history and outcome shifted 30 s earlier, same tag, same speed label.
  Give the range across one-date deletions and exact one-sided whole-date sign
  flips (all signs including zero differences, count ≥ observed). Require p ≤ .05
  and at least five dates with changed decisions. A nonpositive gain retires this
  forecast here, otherwise missing a guard leaves it inconclusive. The control
  tests general paucity of marks, not exchangeability. Also tabulate support for a
  direct fast vs slower contrast within tag × W02 descent × history yes/no.
  Report the mean fast minus slower mark rate over mixed strata, undefined if none.
  No claim of a null biological effect or power to detect one.
* Independently of accuracy, audit **positive evidence** on every trip. Search
  forward for a complete B after A finishes, then another complete A, then another
  complete B with the same local number as the first B. Count each attained prefix
  once. Require ≥0.15 s from previous last click to next first and the final click
  of each member by t+10 s. Allow intervening marks, take the earliest finishing
  qualifying chain for each length (break ties lexicographically by source lines,
  comparing from the last member back). Report whether the same B also finished
  in [A onset−10 s,A onset−0.15 s]. Repeated numbers are only local proxies.
  A→B→A on a fast away trip contradicts a strict terminal pair *in these marks*,
  A→B→A→B challenges a one-off acknowledgement. Neither excludes a longer closing
  sequence, unrelated bouts or a dive signal. Zero such chains leaves it open.

## Try to break the reading

For the positive chains only, exclude lines 52, 129 and 3514, any gap <15 ms,
and every role-1 row whose [T-3074](../../tools/coda-pairs.md) dialogues counterpart
on another tag also has role 1. Reject the entire chain if the anchor fails.
Keep raw mark scores separate. Repeat with 0.5 s clearance and without 061b
(role reuse). Also count literal consecutive chains with no intervening row in
onset order (tie by line), without skipping a disputed mark. Look for reciprocal
support where the same second tag lists the anchor as nonwearer and the next
B as wearer via T-3074. Report all ambiguous links. Require unique counterparts
on that tag in matching order and each onset offset within ±1 s of the
[T-325](../../theories/failed/paired-stay.md) offsets (119a→b −1870.161 s,
078a→c −2466.838 s, 090a→b −1449.714 s, negate in reverse). Drop 078c
from that check at/after 16346 s. Report the other tag's own depth at those two
onsets when supported. No second view counts as another encounter.

For physical context report depth at t and t+10, speed before A and, for
reciprocal marks, the other tag's speed from 6 to 1 s before the copied cue.
Use trailing median of five pressure samples ending at floor(10 × seconds),
in file time with zero fitted delay. Flag if any required sample hits
[known faults](../../tools/s06.py) (inclusive FAULTS or at/after END), straddles the
078c skip, or lies outside file. Check fast-away returns still above 10 m depth
at both endpoints with ±1 s shifts to both observations. This is a sensitivity
check, not a bound on clock error. Do not infer identity, direct paths, hearing
or reaction time from the gap. S01 is partial, has no calibrated propagation,
raw peaks or continuous silence guarantee here. Sparse annotation near the
surface, echoes and mistaken roles could change the reading.

Run `python3 -I experiments/turn-exit/score.py DATA` with DATA/S01 and DATA/S06.
Emit source locators, decisions, exclusions and counterexamples. Test synthetic
agreement, disagreement, boundaries and future edits. Recount by a separate
method. Preserve the plan before scoring. New paired recordings with continuous
audio, independent caller localization and synchronized movement or film could
distinguish a last exchange from two already descending callers.

### Implementation notes, 1 January 2027, before scoring

The mark score uses all S01 rows (including one-click marks), counting B starts
even if another B is in progress. For the chain screens run the 0.5 s, no-061b
and consecutive checks separately against the 0.15 s screened rule. Also report
all three together. A leading B must pass the same row screen, with the original
0.15 s prior margin. For each primary screened chain length print its chosen lines.
For the two-tag check search **every** screened A→B pair within the horizon, not
just the earliest. Count anchors with a supported pair once. Apply the same row
screen on the other tag and require the copied B to start after the copied A ends.
If offsets or assignment conflict, abstain and count the reason. A clock fit or
a second microphone alone cannot establish who clicked. Describe timing at the
recorder. The 10 s pressure check concerns the whole fast-away set and the
subset with a screened return by A. The ±1 s check requires both depths >10 m
at each of −1, 0 and +1 s. The tag and date come from the W02 manifest, including
the year. Use the same printed speed and depth units for both tags. For the
placebo, shift the timestamps of the score windows only, leaving the marks in
place. A date with no changed forecast contributes zero to the mean and flips.

### Post-score challenge · 1 January 2027

At [65477ab](https://github.com/IG-SSP/whales2human/commit/65477ab) the closing rule
lost 27 to 28. Seven of 19 fast-away anchors had another role, four had A again,
none consecutively. Only 2398 had reciprocal support among those seven. I have
seen the S01 neighbourhoods including three earlier B starts on each view
and the two later ones, and the pressure summary. No new forecast. Do the
alternative focal labels contradict the illustrative two-tag reading?

Before opening [S19A](../../SOURCES.md#s19a-retagged-deployment), fix the check:
on the same 090a/b day look up the three preceding B starts, anchor, and
two later B starts (S01 lines 2107, 2109, 2111–2113, 2115 and 2393, 2395,
2397–2400). Seek a unique S19A row on the same first six REC characters
within 0.002 s of TsTo. Check five clicks, four gaps ≥15 ms, each within
0.002 s of S01, and Focal=1 exactly for Whale=1. Use 2 ms as in the
[launch gap screen](../README.md#which-recordings-count), here only to check a
reannotation at the same time. Flag links from [shared marks](../../tools/shared-clicks.csv)
and any disagreement or missing match. This is a label audit on one spent
date, not independent identification. Print the two earlier and two following
B onset intervals for context. Use all figures from the first run unchanged.
