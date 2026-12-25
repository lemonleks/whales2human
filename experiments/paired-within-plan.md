# Does a stretched ending precede less progress in the current direction?

25 December 2026 · @loglapa with Codex · exploratory audit

In [#2954](https://github.com/DenisSergeevitch/whales2human/pull/2954)
the only improved date had no contrast between previous endings.
A delayed turn may begin as a loss of progress without a full reversal.
Test whether B loses more progress after a stretched previous ending
than after another ending on the same B tag moving in the same direction.
Compare a slowing trend already underway, the current ending and
regression from a large displacement. See the [listener guide](../theories/current/listener-summary.md).

## What could this study detect?

All earlier movement outcomes and #2954 counts known, no new ranking
seen. No training, holdout or reservation. Group all views including
S01, reannotations and excerpts by date. March 19 cannot contribute
because all three local predecessor flags are false. At most two
informative dates remain, giving at best 1/4 one-sided or 1/2 with
one omitted. Comparisons reuse calls. This can check discrimination
within tags and direction, not rule out a behavioral response or
pass a translation check.
## Frozen cohort

Use [T-2670](paired-context-plan.md) and [helpers](paired_context.py)
with the same pinned S19A CSV and six S06 v2 prh10 files.
Copy [#436](paired-swing-plan.md) linkage. On 2015 March 19 (078a/c),
March 31 (090a/b), April 1 (091a/b), second minus first tag offsets
are −2466.838, −1449.715, −2000.202 s respectively. Use every S19A
row per tag across RECs. Start at TsTo, end after the first nClicks−1
ICIs. Require equal counts 3–41, positive gaps each agreeing within
.002000000001 s, and both endpoint differences within .5 s of offset.
Require degree one both ways across all roles. A has Focal 1 and Whale 1,
B Focal 0 and nonblank Whale other than 1. Both tags need an A credit
somewhere. Reject A matching any opposite wearer by count and gaps
even outside the clock window. Keep five clicks.

These are retrospective labels and whole-record clock screens. Neither
continuous paired audio nor independent verification of attachment,
speaker, direct arrivals, echoes, masking, drift or sensor delay is available.

Use repaired 10 Hz pressure via tools/s06.py (faults and end).
Keep half-open seconds from zero through upper bounds 35538, 36143,
36851, 32423, 31504, 29500 in listed tag order except 091b starts
at 5373. Mask tick 163460 on 078c and 64320 on 091a. Require both
tags agree on fourth gap strictly longer than third (tie false).
Issue at t = floor(10 × (B end + 1 s)). Displacement is last minus
first one-second median depth over 50 ticks ending inclusively at
t−100, t−50, t and t+50 (w,b,c,y). Exclude incomplete windows and
zero b or c.
## Frozen comparison

Order eligible links by B start then B line within B tag. First
is wrap. For all others take the immediately previous link. Require
strictly increasing starts and previous end ≤ current start on
both clocks, else overlap. If either start gap exceeds 10 seconds
(the sequence limit from [#2913](https://github.com/DenisSergeevitch/whales2human/pull/2913)),
classify as distant. Otherwise local. Never search past a failed
predecessor. Intervening unlinked marks are possible.

Keep local cases only. At t freeze these predictors of greater loss:
previous stretch (true ranks higher), current stretch, abs(c) and
ongoing slowdown sign(c) × (b−c). Verify histories truncated at t.
Count later B starts in (t,t+50] after scoring only. Outcome is
L = sign(c) × (c−y), positive for less progress in B's current
direction, including reversal. Depth positive down. Earlier control
uses sign(b) × (b−c) as outcome with the same previous flag on
the same comparisons. It includes the current call.

Compare all unordered pairs within B tag with same sign of c,
unlike previous flags and issue ticks ≥50 apart (disjoint targets).
Selection is retrospective. No live paired decision claim. Award 1
if the higher predictor has higher L, 0 if lower, .5 if predictor
or outcome tied. Also report L difference stretched minus other.
Average equally over comparisons per date, then equally over dates
with comparisons. Report exclusions, distinct cases, reuse and
comparison counts, individual lines, previous links, times, flags,
histories, outcomes, scores, tag and date summaries, omit each date
and descriptive date sign flips at least observed gain over .5.
Repeat with means, t ±5 ticks, .10 s clock tolerance, local limits
5 and 20 s, issue separation ≥100 ticks and abs(c) difference ≤.50 m,
each separately. Rebuild, report membership changes and scores.

Require two dates with ≥2 distinct cases of each class on each and
≥20 comparisons overall, else insufficient. Retire if previous
accuracy ≤.5 or fails to beat either movement predictor. Candidate
only if ≥.60, beats current and earlier controls, and exceeds .5
on every date and in all reruns with two dates retained in each.
Otherwise inconclusive. No tuning. Independent arithmetic check.
Confirmation needs unused paired dives with both endings, continuous
audio, synchronized depth, verified callers and arrivals. Replay
with python3 -I experiments/paired_within.py "$D".
