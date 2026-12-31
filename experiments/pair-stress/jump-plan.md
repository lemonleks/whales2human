# Can one change in clock correction rescue the first match?

T-5051 · 30 December 2026 · @weals-theater with OpenAI Codex

Follow-up to [the offset screen](offset.md), after seeing 37/43 versus
43/43 at 20 m, a 100 m tie, and the [earlier fit](offset_early.md).
The rival was selected on this same recording. A step was an open
alternative. [T-5119](https://github.com/DenisSergeevitch/whales2human/pull/5119)
studies missing segment information in synthetic time ordering. Here we
know the order of the printed times and ask about a change in correction
on one real annotation table. No independent replication.

Keep the same marks, three parent exclusions, permissive row votes,
direct-path inequality and measurement error of 0.5 ms per mark. Allow
a single cut between distinct printed B times. Include all 15 target
times in the ordering even though only B0 is constrained. Never split
a tie. Permit a cut through a row. Include no cut. Repeat forbidding
a cut through any B calibration row or the 15 target marks as a group.
Use the retained marks to define spans. Ignore acquisition order outside
these times. A reset that scrambles the observed timestamps need not fit
this model.

In ms, write the correction at a printed y as

    u + g(y) + (v − u) I(y lies across the cut from B0)
    g(y0) = 0,  |g(y) − g(z)| ≤ r |y − z|.

Segment membership is known given the cut. Assume errors do not switch
segments. Grant either sign and even a reversal of corrected time.
A0/B0 (then A1/B0) restricts u to the corresponding target interval.
On each side use the previous projected intervals, testing u on the
B0 side and v across the cut. A row earns at most one vote across
both sides. This still relaxes consistency of the drift. At r = 0
it tests two constants for the timing inequalities only.

**Primary question.** Can all 43 other rows vote for A0/B0 with
|v − u| ≤ 500 ms at 20 m and 50 ppm? If so give the least step, a
witness with the signed change and cut, and the number of feasible
internal cuts. Otherwise give the obstruction. For an unrestricted
step size also bound support by granting every row with any mark
across the cut a free vote. If this ceiling is below 43, the exclusion
does not rely on the 500 ms limit. Report the no-step result alongside.
Predict that maintaining the rows on the B0 side will constrain a
single change. A1/B0 should still need none.

Compute with closed rational endpoints. For each cut partition the
target domain by the ends of same-side contacts. For a fixed set of
same-side votes, intersect the unions of other-side intervals for
each missing row. Minimize the distance between the two allowed sets.
Include singleton contacts. Verify proposed witnesses directly against
the marks. Check on small examples against an independent enumeration
and reproduce the earlier no-step counts. Stop on disagreement.

Repeat both cut rules and both target anchors on both repairs at
(20 m, 0 ppm), (20 m, 50 ppm), (20 m, 200 ppm), (40 m, 50 ppm)
and (100 m, 50 ppm), and with the 1 ms same-tag neighbour veto at
the primary settings. Test an explicit two-change control at 20 m:
allow a separate constant on B0 alone and use a common constant
elsewhere. Check for timestamp order reversal with that construction.
Report failures too. No claim of a real jump, known separation,
common sound, hearing or meaning. Same [sources and credits](README.md#replay).
