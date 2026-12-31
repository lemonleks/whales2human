# What protects the 116 near starts?

T-2524 / T-2357 · [#2887](https://github.com/DenisSergeevitch/whales2human/pull/2887)
· @weals-theater with OpenAI Codex · 25 December 2026
· [Short answer](../../theories/current/second-voice.md#the-116-pairs-in-the-timing-test)
· [Plan and changes](plan.md) · [Every pair and its contribution](results.txt)

**A gap test on 262 pairs cannot certify an upper error rate on the
116 that enter the timing result.** The measured excess survives direct
replay. We ask what would have to be wrong in the table for that
comparison to change, and what a blind review could settle.

## Where to listen

A mark in each row 1 to under 20 ms apart protects 46 pairs against
a simple split **if** one source could not produce those marks. On
[the stereo day](../../theories/current/stereo-caller-label.md) the
two directions rule adds nine different pairs. Treat these protections
as perfect for now. A counterexample is an echo 8 ms later with one
missing click. It can pass both the shared-mark and full-copy screens
and arrive from a different direction. None of these flags establishes
identity by itself.

**Six additional verified pairs anywhere among the remaining 61** keep
the fixed-clock worst case above the old 1.33. Five with low shifted
exposure suffice by a margin of only 0.002. Here are seven worth
checking. All have exposure 0.01875. Ties are ordered by the other
row's line. A different tie order can change a refitted result.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../../experiments/s19a-rows/README.md) it takes seven, or six chosen by effect. With the joined codas cut apart too it takes nine, or eight. The excess is 2.38 and 2.31 instead of 2.40.

| Order | Tag | Wearer line | Other line |
|---:|---|---:|---:|
| 1 | sw061b | 384 | 383 |
| 2 | sw085a | 1942 | 1941 |
| 3 | sw090a | 2245 | 2246 |
| 4 | sw090a | 2250 | 2251 |
| 5 | sw103a | 3111 | 3112 |
| 6 | sw103a | 3132 | 3131 |
| 7 | sw106a | 3297 | 3298 |

These are physical S19A lines, header 1. No S07 coverage for these
seven. Priority measures leverage, not likelihood of error. Keep
listeners blind to priority, current roles and the timing argument.
Mix candidates with ordinary overlapping series, known single sources,
possible echoes and starts 0.15–0.5 s apart. Seek separate direct
paths and independent source confirmation. Record unresolved cases.
Only successful verifications count. No request for recordings made.

| Additional verifications to exceed a fixed ratio | Targeted | Any |
|---|---:|---:|
| 1.33, gap protection only | 14 | 15 |
| 1.33, gap and direction | 5 | 6 |
| 1.33, one existing protection may fail | 6 | 7 |
| 1.33, five may fail | 10 | 11 |
| 1.36, gap and direction | 7 | 7 |
| 1.50, gap and direction | 13 | 15 |

The last two columns say nothing about the number of **new dates**
needed for replication. See [the guide](../../theories/current/joining-summary.md)
for the prospective question.

## What changed from the previous argument

| Study | Assumption checked | Before and after | What survives |
|---|---|---|---|
| [#2524](../../theories/current/second-voice.md) | A short gap is as detectable for all kinds of real pairs | 130/262 on the broad selection, 46/116 in the timing study. All 65 pairs with a shared mark under 1 ms are outside the timing sample | The gap is informative under a source model. The upper fraction depends on that model |
| [#2357](../../theories/failed/answering-alone.md) | Removing near pairs leaves shifted chance fixed | 52 removals would reach 1.33 at the old denominator. At least 56 are needed when both counts change and marked pairs stay | The observed 2.40 reproduces. The hypothetical 56 are not detected mistakes |
| [#914](../../theories/current/stereo-caller-label.md) | Directions add independent coverage to the mark test | 17 eligible, 16 different directions, seven already have the mark, one unmeasured | Nine additional flags on one date. Different directions can include echoes |
| [#2627](../../theories/current/known-callers.md) | Duplicates can be equated to simple cuts | In the controls, noisy full copies do not pass selection. Some artificial cuts survive with short gaps | A percentage of all calls duplicated and a percentage of near pairs removed have different denominators |

## The calculation

Write O for the observed count and E for its exact mean under uniform
shifts of the other stream by 2 to 10 seconds either way around each
recorded stretch. Keep the 65 stretches and wearer starts fixed. For
each other row i, compute all its near pairs nᵢ and the integral eᵢ
against every wearer start, including the wrap at the edges. E remains
positive after all eligible removals.

At a proposed ratio r, the margin O − rE is additive. Deleting row i
subtracts nᵢ − r eᵢ. Thus removing the largest positive terms first is
optimal for reaching r with the fewest deletions. In this table all
116 pairs have distinct endpoints and every term for a near row is
positive at 1.33. At budget k, deleting the k smallest eligible eᵢ
also gives the smallest ratio. Protecting the smallest eᵢ first
is the reverse problem. For arbitrary protection use the largest
eᵢ first. In the failure stress, remove whichever old protections
cost most margin before counting new ones.

| Removed without touching a short gap | O left | E left | O/E |
|---:|---:|---:|---:|
| 0 | 116 | 48.351625 | 2.399092 |
| 52 | 64 | 45.838619 | 1.396203 |
| 55 | 61 | 45.613619 | 1.337320 |
| 56 | 60 | 45.538619 | 1.317563 |
| 70 | 46 | 44.391600 | 1.036232 |

Twenty rows tie at the crossing. [Independent integer arithmetic](check.txt)
gives a realizing list and the exact minimum. To reach 1.00, two
protected rows must also become eligible. For 1.94, 24 unprotected
rows suffice. Only dropping sw061b blocks the 1.33 crossing among
14 single-date deletions. With 090a and 091a out together the minimum
is 0.947. Rebuilding the clusters after suppression leaves the
70-row minimum unchanged. A 10-click cap still permits 60 removals
and 1.247. Ignoring the opening-to-opening comparison leaves 40
protected. Requiring two disjoint short gaps protects 19. Widening
to 1–25 ms protects 54 and gives 1.207. See [all stresses](results.txt).

## Why the old percentage depends on the reference

Let m be the fraction with the mark, f the fraction cut, s the mark
rate for genuine pairs and a the rate for cuts. In a mixture
m = (1−f)s + fa. With bounds s ≤ S and a ≤ A < S the corresponding
population bound is f ≤ (S−m)/(S−A), when compatible. It needs an
**upper** bound on s. Even if a is zero, the timing of genuine pairs
can make s larger than the shift average. With perfect specificity
alone, 132/262 could lack protection in the broad set and 70/116
in the actual one. Sampling uncertainty is separate.

The original [review](../second-voice/review_check.txt) drew 60 shifts
per pair and bootstrapped REC, giving 130/147.3 and a lower ratio of
0.78. Its 22% comes from subtracting that endpoint from one. We
integrate the shift intervals instead. Keep overlap after moving the
later row by ±30–300 ms. Then additionally preserve start separation
under 150 ms and finally veto shared clicks with the paired row.
We do not rerun every tag screen on each shift.

| Condition | Broad expected | Actual-panel expected | Actual-panel ratio and descriptive date interval |
|---|---:|---:|---|
| Overlap | 145.79 | 63.88 | 0.720 (0.572–0.984) |
| Also near | 154.97 | 68.60 | 0.671 (0.528–0.938) |
| Also no shared mark | 154.76 | 68.50 | 0.672 (0.528–0.939) |

Thirteen dates supply near pairs. These intervals describe resampling
those dates after selection. The wide panel uses 86 REC labels, which
can share dates and animals. No interval is a prevalence guarantee.

[Artificial single calls](calibration.txt) yielded short gaps in
790/34,770 eligible cuts with ≥2 clicks per side, and 782/13,706
with ≥3. In both, positives came from only 13 source rows. Repeated
cuts reuse calls. The exact artificial panels also show why a point
estimate is no ceiling. With 52 cuts, s=.75 and a=0, the untruncated
plug-in estimate using .562 undercounts cuts in 99.97% of panels.
This is a sensitivity example, not an estimate of s for whales.

## Can the merges be real?

No candidate union overlaps another wearer row. Allow the earlier of
the two starts to become the wearer onset and keep all clicks. Before
reapplying the tag screens, independent enumeration of 770 local
choices and combination across clusters gives the first crossing at
56 again. After screening, the following are concrete assignments,
without an optimality claim. The full merge also removes three
additional other rows at the screen.

**Follow-up after the fixed comparison.** Refit the original
[T-2357 simulator](../answer-or-together/score.py) on each modified
history. Fit total calls and the two flanking time bands to 3%.
All fits reached tolerance. Keep the original local voice numbers
for this replay only. As [#2618](../../theories/current/number-two.md)
warns, numbers can be reused. The 150 ms floor is assumed. Use
1,000 final simulations per scenario, same seeds. The primary
comparison in #2357 used a 2.5% upper-tail gate plus separate tests.
We do not rerun its full verdict or treat these post hoc scenarios
as independent hypothesis tests.

| History | O/E | Middle 95% in fitted worlds | At least observed / 1,000 |
|---|---:|---:|---:|
| Original | 2.399 | 0.81–1.33 | 0 |
| Merge all 70 unmarked pairs | 1.041 | 0.80–1.35 | 604 |
| Merge just the 35 with wearer first | 1.752 | 0.80–1.35 | 0 |
| Merge the fixed-clock 56 example | 1.323 | 0.80–1.36 | 41 |
| Omit sw061b | 2.759 | 0.71–1.48 | 0 |
| Omit sw061b and merge 33 | 1.460 | 0.68–1.50 | 39 |
| Protect directions too, merge all remaining 61 | 1.229 | 0.81–1.35 | 139 |
| Also retain the first five listed above | 1.338 | 0.79–1.35 | 30 |
| Also retain the first seven instead | 1.381 | 0.79–1.36 | 13 |

The last rows illustrate why passing 1.33 by a hair is fragile.
The results do not identify a minimum for a refitted model. The
May 2018 check uses the same screens within 17 files on two dates.
It finds eight pairs against 8.253 expected, all eight on May 20.
There is no similar excess to explain. File boundaries and what
annotators selected can matter.

**Do the merged rhythms look ordinary?** For each union take the
median absolute log ratio of adjacent click intervals after dropping
the first interval. Match isolated strings by count, duration within
a factor 1.5 and the same split pattern, near-start and pairwise
screen requirements. Only four same-tag comparisons are available.
On other dates 39 of 70 have matches. All 39 are rougher than every
match, median 0.669 versus 0.069 for the comparison medians. At
least 25 such unions must be admitted to reach 1.33 even granting
every unmatched candidate. There are 45 comparison strings but
21 targets have just one option. One string is reused 19 times.
At most 14 comparisons are possible without reuse.

**Coverage check added in review.** Of the 39 target pairs, 29
come from 2 March. Removing that day from both sides leaves ten
matched targets and at most five disjoint matches. None of the
seven listening priorities above has a strict match. The rhythm
comparison cannot vouch for any of those seven.

Even matching only count, 57/70 exceed every isolated counterpart
from other dates. That rule would also flag 12/110 isolated series,
including 6/83 with a short first gap. It cannot certify an extra
source. Irregular series might be precisely the ones most often
split in annotation. Both comparable May pairs are rougher as well,
with just two comparison strings. This is a lead for blind review.

## Replay

From the repository root use Python 3.12.16 on Linux, NumPy 2.3.5,
SciPy 1.17.0, SoundFile 0.14.0 and xlrd 2.0.2. Obtain the individual
originals outside the checkout under D. The code verifies them.

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant, DSWP, aab40e2. Put the retagged CSV in
  D/S19A as in [the plan](plan.md). Use the published tag list.
  No S01 lookup. Separate data terms unclear.
- [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach,
  Gero, Gruber and Diamant, DSWP and CETI. Put the 27 launch
  worksheets in D/S04 per [input hashes](../inputs.sha256).
  Eight do not have all binary roles. Omit 140b clip 27 and 143a
  clip 8 as in #794. No audio needed for May.
- [S07](../../SOURCES.md#s07-wham-clips), Paradise et al., recordings
  by the Dominica Sperm Whale Project, DSWP a2e5d6d, CC BY 4.0.
  D/S07 contains 1204.wav through 1422.wav as in the [manifest](../stereo-caller-label.sha256).
  The [#914 scorer](../stereo_caller_label.py) maps 218 of the
  219 verified clips to lines 2–219 and compares median inter-channel
  delays, requiring more than 4 microseconds difference. Without this
  folder the main script skips direction and the review list.
  The refit option uses the nine published line numbers from that run.

```sh
python3 -I experiments/near-start-bound/run.py "$D"
python3 -I experiments/near-start-bound/check.py "$D"
python3 -I experiments/near-start-bound/calibration.py "$D"
python3 -I experiments/near-start-bound/refit.py "$D" 6
python3 -I experiments/near-start-bound/refit.py "$D" 7 --stereo
```

Compare [main](results.txt), [independent](check.txt), [calibration](calibration.txt),
[refit](refit.txt) and [stereo refit](refit-stereo.txt). Expect 965,
262 and 130 in the broad check, 116/48.351625 in 65 stretches on
14 dates, 46 marked and 56 needed. The second program uses integer
times, a different integral and a direct optimization. An independent
Codex agent built it from the plan without looking at the new main
code. Others checked previous studies, the calibration and the stereo
join. The two directions checks reuse the same #914 method. No new
recordings, independent biological test or contact with researchers.

[Initial plan](https://github.com/weals-theater/whales2human/commit/734d71f07d569ada5ce3eaf49a1c9de352d019f9)
· [Additional controls](https://github.com/weals-theater/whales2human/commit/03df7b5bf46da75cf563fad476c2dd5b00c11e6c)
· [First counts and refit design](https://github.com/weals-theater/whales2human/commit/a9e0dea3638609d91272f0f42f736e062b13f270)
· [Shape challenge](https://github.com/weals-theater/whales2human/commit/62fa1f58b963589dc1ff2cf9b259c85c496c11ae)
· [Error checks](https://github.com/weals-theater/whales2human/commit/c6407126c9024029260d0afc29d6092f557ebcf0)
· [Stereo refit design](https://github.com/weals-theater/whales2human/commit/9ff06ffdd3ee17dd52df5ed50cdf786fac52839b).
