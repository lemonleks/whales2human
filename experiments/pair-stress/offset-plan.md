# Does the disputed assignment survive a clock built without it?

T-5051 · 30 December 2026 · @weals-theater with OpenAI Codex

This extends the [original plan](plan.md) and the post hoc
[5 ms alternative](cap.md#targeted-5-ms-alternative). [T-5049](https://github.com/DenisSergeevitch/whales2human/pull/5049)
and [T-3435](../common-tag-clock/README.md) concern the same
31 March 2015 date, sw15_090a/b. We already saw a first-to-first
match on 2164/2452 outside the catalogue gate and 15 local
alternatives A1…15 to B0…14 (zero based). We also know the
physical contradiction at the published clock. Can a quite
different offset rescue A0/B0 **while allowing the other rows
to share clicks**? This is a deterministic stress test on the
second bout, no new audio, forecasting, independent date or claim
of direct sound. A and B are receivers. No identity is assumed.

## Remove the proposed answer from calibration

Use the inputs pinned in [the replay](README.md#replay), in
particular T-5049 transport.py and the two repaired versions
sum and s01. Only the S19A times, S01 alternative split and
T-4592 repairs matter. Take every sw090b row with the same
Tag, REC, Bout as line 2460, except **every** part of original
2452. On A take all sw090a rows of the deployment, excluding
2164 and 2165. Lines count the header. Use printed TsTo and
cumulative positive printed gaps up to nClicks or first
missing/nonpositive. No catalogue links, elapsed-time selection,
first-click preferences, pressure, known offset, direction, role,
focal credit or IPI. No trimming. [Known faults](../../tools/known-faults.md)
include shared marks, silent gaps in the tables and conflicting
date labels. Keep the physical day together. Count at most one
vote per B row, allow reuse of A marks and compare a second
calculation vetoing each calibration mark within 1 ms inclusive
of a different row on its own tag (search the complete deployment).
Also check the original rows without repairs for calibration,
with the target fixed to the sum split. No missing mark is silence.

## A vote is only a necessary timing condition

Use ms on the A clock, 1500 m/s straight paths, simultaneous
receiver separation at most D = 20 m and receiver speed at most
V = 5 m/s. Each printed time has error at most e = 0.5 ms on
its own clock. Write true conversion as t + U(t), any offset
with |U(t)−U(s)| ≤ r |t−s|, r = 50 parts per million. This
allows variable drift as in [T-4932](https://github.com/DenisSergeevitch/whales2human/pull/4932).
At the earlier reception the remaining path difference is at
most D plus the later receiver's travel until arrival. Thus
the time difference cannot exceed 1000 D / (1500−V) ms.
For every Cartesian pair of marks (x,y) on A,B form the closed
interval centered on x−y with half-width

    1000 D / (1500−V) + (2+r)e + r |y−y0|.

Here y0 is B0 of the disputed row. A shared direct arrival must
put U(y0) there. Union the intervals within each eligible B
row. Sweep all distinct endpoints, counting closed endpoints
before removing intervals. Score each offset by the number of
row unions containing it. This relaxes consistency between
pairs and gives an upper bound even when assignments and clock
rates are chosen after the fact. For a simple achievable score
in the timing screen repeat the construction with r=0, taking
the leftmost offset of maximum support. No trajectory claimed.

## Decision, alternative and limits

For each target pair use the same interval formula. Find the
highest row support anywhere, within A0/B0, within any of the
15 alternatives, within their common intersection and within
any other A mark to any of the 15 B marks. For this last scan
allow all A deployment marks including 2164/2165. Report
admissible partners per B mark at the constant-clock calibration
score, counting a pair if its interval intersects the variable
rate upper level set. Also count how many of the 15 alternatives
pass at the selected constant offset with r=0. If the upper bound
for A0/B0 falls strictly below the best constant score, report
the deficit and minimum rows incompatible with A0/B0. If it
ties or exceeds it, leave the comparison open. A competing
partner with the same support defeats a uniqueness claim.
A missing B mark is allowed. No support count requires a mark
to have a partner.

Repeat the primary calculation with one change at a time, D = 40
and 100 m, e = 1 ms, r = 0 and 200 ppm, then all three wider
settings (100 m, 1 ms, 200 ppm). Report negative controls and
every tie. Check the main ceiling independently by counting
over rows on the restricted domain without using the sweep's
row unions. Include a synthetic boundary, a tie, a row with
several qualifying clicks, and a clock that can bend. Numerical
uncertainty must be smaller than the endpoint separation or
resolved exactly. An offset jump, an echo or an unmarked partner
can violate the interpretation. These comparisons cannot decide
which arrival is real or what a whale heard.
