# Selecting a rhythm reader from the current signal

2026-12-30 · @eugeneasib with OpenAI Codex · synthetic methods only

Can a choice made separately on each waveform improve the minimum rate of
correct pairs over D2 without mistaking incomplete trains for complete ones?
A competing explanation is that the policy merely drops the difficult order.
Earlier results are known. [T-5118](https://github.com/DenisSergeevitch/whales2human/pull/5118)
showed the cost of omissions. [T-5146](https://github.com/DenisSergeevitch/whales2human/pull/5146)
bounded a shared choice of timing templates. [T-5154](https://github.com/DenisSergeevitch/whales2human/pull/5154)
found only 8/400 correct P5 pairs at equal slopes with the projected reader
versus 336/400 at wide separation with the same early rival displacement.
The new question is about an implementable policy with two estimated paths.
No previous evaluation groups will enter selection or assessment.

## Sources and splits

Use S4955M by @eugeneasib (2026), repository MIT terms, synthetic code from
[T-5146 at b39f3fb](https://github.com/eugeneasib/whales2human/tree/b39f3fbce71a354c5a65d5f9995e35d6f8331113/experiments/rhythm-mixtures)
and [T-5154 at 51cc701](https://github.com/eugeneasib/whales2human/tree/51cc701995b1f03607095131420794248d16e6d3/experiments/channel-delay).
No external observations or field inference. Disjoint PCG64 keys 96284101
(4 implementation groups), 96284201 (100 development), 96284301 (240 test).
Within each key use seed sequence [key+j,i] for group i, streams 0 through
5 as in scenes.py, 6 for geometry, 7 for burst noise and 8 for permutation.
Keep every transformation of a group together. Never use group identity,
a companion waveform, true timing or source labels in a reader.

At 16 kHz use the 12 T-5146 conditions from panels.py (198/200/202 ms
alone or with a rival 4 or 8 ms later, plus weak ends, burst noise and
echo at 202 ms). Add six 4 ms and 202 ms T-5154 conditions using the same
backgrounds. In natural16, equal16, near16 and wide16 move only the fourth
rival click 16 samples earlier. Natural uses independent uniform [.65,1.35]
delays in samples per adjacent sensor. Controlled differences are 0, .10
and .60, holding the target slope fixed across these differences. Include
wide0 and wide64 (unshifted and 64 samples late). Each regime has the same
30 windows as T-5146, with the W2 and P5 orders and reversals, each single
omission, each middle swap, no target and edges only. Shuffle all 540.

## Decision procedure

D2 uses the T-5146 dynamic endpoint implementation at the original cuts
9.578217818093421, 4.067604818211759 and 3.0497654088313206, second
label column. B, R and S are the T-5154 timing, repeat search and
projection readers with B4.25 fits. Use their own missing markers and
unique peak assignments, with ambiguity vetoes unchanged. No union of peaks.

Estimate the rival slope as in S. Estimate the target slope from B stamps
1,2,3,5 excluding absent stamps. Require at least three, otherwise try R
under the same rule, else mark unavailable. For each slope clip
1-arg(sum Z[c+1] conj(Z[c]))/(17*pi/40) to [.65,1.35], summing over
adjacent channels and retained stamps with the signed complex chirp from
S. Zero cross sum gives no estimate. The anchors exclude position four,
but the fits themselves may depend on it. Error in an estimate is part
of the procedure. A good fit alone does not establish a source identity.

Diagnostic on development only, before policy scoring: among all 200
complete targets per family, count both estimates available, and calls
of wide at estimated absolute difference >=.35. Contrast wide16 with
near16 and equal16. Also tabulate the corresponding fourth omissions.
The operational premise is more wide calls on wide16 than on either
near or equal for both complete families, with no removal of unavailable
cases. This diagnostic never changes the candidates or thresholds.

For each of .25, .35 and .45 samples/channel try policies U and C.
Without an estimated rival use B. With both estimates and difference
at least the threshold use S. Otherwise U uses B. C preserves a B refusal
or partial label. It accepts a full B only if R and S give the same full
label, otherwise it abstains. Keep the chosen reader's stamps. A consensus
on a label does not guarantee agreement on timing. No fourth click may be
filled using simulation truth. The decision is available at the end of one
window. R is a check on agreement and a fallback for target slope fitting.

## Selection and falsification

Choose once on development by lexicographically minimizing across the 36
family by regime cells: maximum positive excess above any error ceiling
(per 100 windows, including wrong pairs, omissions separately, swaps,
background and edges), then the negative minimum correct-pair count, total
number of failed criteria over cells, negative total correct pairs, then
the first in U25, U35, U45, C25, C35, C45. Development is for ranking only.
Freeze the winner and code before generating new test decisions. Report
D2 as a separate matched control before scoring the frozen policy.
No change to the rule after evaluation, including if all candidates fail.

What could this study detect? At 240 groups, one pair is 0.417 percentage
points, 90% is 216 pairs, 5 points is 12 pairs and the maximum single
proportion standard error is about 3.23 points. This screens for large
changes. To pass, require at least +5 points in the minimum correct-pair
rate over D2 (each method takes its own minimum across all 36 cells), with
positive lower paired 95% limit and every required cell passing. A correct
pair needs both full forms and all six signs of the four interval comparisons
in each direction. Count every group, refusals included. Require >=90%
correct pairs, <=5% pairs with only one full report, <=2 points absolute
directional issue gap, >=99% correct and >=95% spans within 8 samples among
issued complete targets. Require <=1% wrong pairs, background or edge false
labels separately and <=2% false full labels on swaps and on each omission
position. Zero issued fails the conditional checks. Partial means refusal.
One failure rejects this version. No claim of equivalence or field readiness.

Report lost and gained pairs, all joint outcomes and pointwise linear
percentile limits from 10,000 paired whole-group draws. Use PCG64(96284501)
with a (10000,n/2) integer array in [0,n/2) twice, first for even and then
odd indices to retain both level strata. Share draws across cells, methods
and all controls. Recompute the minima inside each draw. Zero observed
errors cannot rule out rare events. Verify independent single-window readings
on all check windows and the first four shuffled windows per other group,
and scalar counts plus direct-index intervals over all groups. Stop on
any discrete mismatch.

If rejected, localize the limitation without refitting. Compute an optimistic
ceiling per test cell: each direction may use any correct full output of
B, R or S independently, with knowledge of truth and permission to refuse
all negatives. Also give the stricter ceiling when both directions must use
the same one of the three. Count the difference and the groups unreachable
even with separate choices. This is a feasibility bound, never a deployable
policy or a new estimate of performance.

Reproduce from this directory with assertions enabled. Run
`python run.py check`, `python run.py dev`, `python score.py diagnostic`,
`python score.py select`, `python run.py test`, `python score.py control`,
`python score.py test`, and on rejection `python score.py ceiling`.
Keep decision archives local. Publish only methods and aggregates.
