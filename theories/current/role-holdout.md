# Does a cue travel to wearers and social units outside training?

T-1004 · [#1004](https://github.com/DenisSergeevitch/whales2human/pull/1004)
· @weals-theater with OpenAI Codex · exploratory · 21 December 2026

[Plan](https://github.com/weals-theater/whales2human/commit/5922ac7fadb47fe2abfa7382e88842fa5e3c1254)
· [Replay](../../experiments/README.md#excluding-wearers-and-units)
· [Check](../../experiments/role_holdout_check.py)

**Delay loses to the training median on average in both panels with social units held out.** Its gain over timing history is −.0019 on all 181 trials and +.0104 on the 170 with agreement across three tables. The first estimate changes sign when single dates are omitted (−.0081 to +.0049). The second stays positive (+.0030 to +.0196).

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the delay gains
.0055 over timing history on 182 trials, and −.0002 to +.0127 when
single dates are omitted. With the joined codas cut apart too it gains
.0085, and +.0020 to +.0167. But it still loses to the training median
(error .865 against .737), so it fails the planned test of local
advantage as before.

Delay fails the planned test of local advantage. The separate Median threshold is inconclusive because only four of five required dates vary in both cue and outcome. All seven questions lack independent confirmation.

## Which dates could be new?

[#992](https://github.com/DenisSergeevitch/whales2human/pull/992)
used missing-cue bounds on two May dates. Here audit linked
labels and test transfer on earlier dates with observed inputs.

- [S19A](../../SOURCES.md#s19a-retagged-deployment) contains
  3,933 rows on 14 dates across 23 tags. The
  [S81A workbook](../../SOURCES.md#s81a-april-annotations)
  has 3,948 rows with IDs, the same dates and tags and 15
  additional call IDs. Nine have one mark, six have two.
- All 1,375 [S58B](../../SOURCES.md#s58b-spectral-labels)
  paired hand and automatic labels have workbook IDs. Six are
  outside S19A. Two have one mark and four have two. They
  contribute zero five-click openings.
- The 3,840 [S01](../../SOURCES.md#s01-dominica-dialogues)
  dialogue rows use 22 of the 23 deployments, lacking sw103a.
  By exact recording string and start, 1,047 distinct S01
  locations are absent from S19A. Shortening to the six-character
  tag prefix leaves 93 such locations. Recording names differ.
  Neither locator count is a count of independent encounters.
  A different tag depiction of the same date would also be ineligible.
- At storage precision of 10⁻⁷ s, require one row per REC and
  onset in each of the three tables with the same Whale role
  number and click count. Of 3,933 rows 2,740 agree. Use this
  as a sensitivity screen on all three calls of a trial. It is
  an annotation check, with no claim of true clock precision,
  identity or a new biological sample.

## Seven tests with the same split

Use T-992 local roles within REC containing an underscore in
S19A. Wearer means role 1, focal 1 with positive ID excluding
9999. Other means role 2, focal 0 and ID 0. Require a unique
start, ≥3 clicks, positive gaps, A end at least 50 ms before
the next marked B starts. Compare equal-length wearer calls
on different tags that day using maximum absolute gap difference.
A disputed wearer call is excluded, not counted as a second view.

- For the four label tests A is a five-click wearer clear by
  more than 2 ms. Link both S58B tables by coda ID, focal
  status, name and hand-table duration within 1 ms of summed
  gaps. Require five automatic a/i labels. P is the latest
  eligible other call ending 50 ms to 60 s before A. B is the
  next marked call, also other, starting within 10 s of A end.
  At A end predict from timing, previous shape, counts and the
  following added cue. P and B may be different animals.
- **Delay**. For binary hand labels, disagreement with automatic
  majority predicts a longer log wait until B. **Isolate**.
  A different centre flanked by matching labels predicts a larger
  change from P to B in log second/first gap. **Switch**. More
  switches in the last two transitions relative to the first two
  predict a three-click B. **Pair**. For a 3:2 split, adjacent
  minority predicts both opening gaps of B lengthen versus P.
- For the other three tests use consecutive starts, wearer P and
  B with the same ID, other A. Require ≥2 ms clearance from
  competing wearer credits, P ending before A, successive starts
  within 30 s, first two gaps ≥10 ms. **Pulse**. With first
  three pulse intervals in [1,10] ms in both P and A, at A end
  count strict crossings of P's pulse median by adjacent A
  measurements. More predict a reversal in first vs last gap
  order between P and B. Keep timing history without pulse data.
- **Median** and **Maximum**. Use the tag with most valid known
  wearer rows with a recording suffix, lexical tie break. Require
  four marks with the third gap ≥10 ms in each call. At B click
  three given a fourth, forecast whether gap three of B exceeds
  the median of P's first three or the maximum of B's first two.
  Add the corresponding flag for A. History already knows A's
  actual third gap and log ratio to its threshold. This flag
  adds a nonlinear representation of observed timing.

## Blocking

Discard dates with fewer than two trials per task. Compare D
(leaving out each test date), W (also excluding its wearer IDs)
and U (also excluding its wearer Unit codes). The grouped wearer
is A for label tasks, P for the others. No eligible triple has
missing unit or the placeholder ZZZ. Require two training dates,
ten cases and a varying training cue and outcome. Abstain otherwise.
For comparisons use only test dates available under all three
splits. Rebuild the panels after applying the agreement screen.
Local callers may remain shared across units. Neither role
assignment nor blocking resolves audibility, travel time or context.

Fit history H and history plus cue C using training population
scaling, ridge 10 with free intercept. Compare M (training median
for continuous outcomes or prevalence for binary) and R (the C
model with the next cue in within-date REC and onset order,
wrapping at the end). R is a negative control, not a forecast.
Use absolute loss for Delay and Isolate, clipped Brier otherwise.
Average dates equally. Overlapping trials and related contrasts
are dependent. Direction expected positive.

A nonpositive gain over any control in W or U fails local advantage.
Support requires five test dates varying in both variables and
positive slopes and gains across omissions and agreement checks.
Omit one fixed-loss date at a time. No parameter tuning on these
previously examined dates.

## Counts and errors

Raw counts precede the two-trial date gate. Kept counts include
trials later lost to training abstentions. Common counts reflect
the intersection. V counts jointly varying test dates.

| Test | Raw | Kept | Common | Dates | V | D H/C | W H/C |
|---|---:|---:|---:|---:|---:|---|---|
| Delay | 182 | 181 | 181 | 10 | 4 | 0.897210 / 0.881331 | 0.923049 / 0.922105 |
| Isolate | 199 | 198 | 198 | 11 | 5 | 0.109659 / 0.109993 | 0.109020 / 0.109790 |
| Switch | 199 | 198 | 155 | 9 | 0 | 0.027588 / 0.027721 | 0.025380 / 0.025389 |
| Pair | 15 | 13 | 4 | 2 | 0 | 0.311897 / 0.312621 | 0.311897 / 0.312621 |
| Pulse | 99 | 99 | 99 | 12 | 5 | 0.062416 / 0.065068 | 0.064485 / 0.067491 |
| Median | 72 | 72 | 72 | 11 | 4 | 0.069166 / 0.058041 | 0.071964 / 0.059598 |
| Maximum | 72 | 72 | 72 | 11 | 1 | 0.056160 / 0.056082 | 0.057788 / 0.057703 |

### U split

Last column gives the range of mean H−C across date omissions.

| Test | Trials | Dates | V | H | C | M | R | H−C range |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Delay | 181 | 10 | 4 | 0.865805 | 0.867719 | 0.736257 | 0.878608 | -0.008075 to 0.004874 |
| Isolate | 198 | 11 | 5 | 0.109434 | 0.110341 | 0.103203 | 0.109862 | -0.001014 to -0.000448 |
| Switch | 155 | 9 | 0 | 0.021346 | 0.021301 | 0.002285 | 0.021305 | -0.000008 to 0.000055 |
| Pair | 4 | 2 | 0 | 0.311897 | 0.312621 | 0.274793 | 0.311733 | -0.002245 to 0.000798 |
| Pulse | 99 | 12 | 5 | 0.078417 | 0.077763 | 0.060896 | 0.077488 | -0.001933 to 0.001245 |
| Median | 72 | 11 | 4 | 0.063823 | 0.056492 | 0.118453 | 0.067595 | 0.003909 to 0.009642 |
| Maximum | 72 | 11 | 1 | 0.047089 | 0.047001 | 0.041774 | 0.047252 | -0.000092 to 0.000269 |

### U split with three-table agreement

Last column gives the range of mean H−C across date omissions.

| Test | Trials | Dates | V | H | C | M | R | H−C range |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Delay | 170 | 9 | 4 | 0.891574 | 0.881175 | 0.728606 | 0.884076 | 0.003037 to 0.019585 |
| Isolate | 184 | 10 | 4 | 0.101307 | 0.100900 | 0.094421 | 0.100738 | 0.000228 to 0.000709 |
| Switch | 142 | 8 | 0 | 0.001572 | 0.001583 | 0.002665 | 0.001588 | -0.000030 to 0.000007 |
| Pair | 4 | 2 | 0 | 0.311897 | 0.312621 | 0.274793 | 0.311733 | -0.002245 to 0.000798 |
| Pulse | 90 | 12 | 4 | 0.071879 | 0.072564 | 0.056300 | 0.071439 | -0.001995 to -0.000197 |
| Median | 65 | 11 | 4 | 0.067169 | 0.054718 | 0.118741 | 0.069180 | 0.008222 to 0.016549 |
| Maximum | 49 | 9 | 0 | 0.006995 | 0.007118 | 0.001543 | 0.007252 | -0.000190 to 0.000090 |

### U split on each common date for Delay and Median

| Test | Date | Train | Test | H | C | M | R |
|---|---|---:|---:|---:|---:|---:|---:|
| Delay | 2014-04-24 | 159 | 4 | 1.611546 | 1.565247 | 1.778964 | 1.565247 |
| Delay | 2014-04-29 | 131 | 2 | 0.696615 | 0.728528 | 0.888103 | 0.728528 |
| Delay | 2015-03-02 | 143 | 38 | 0.975492 | 0.946974 | 0.546267 | 0.946974 |
| Delay | 2015-03-19 | 134 | 12 | 0.464312 | 0.437721 | 0.204925 | 0.437721 |
| Delay | 2015-03-26 | 134 | 28 | 0.844455 | 0.884694 | 0.781294 | 0.901071 |
| Delay | 2015-03-31 | 110 | 31 | 0.889007 | 0.947192 | 0.541709 | 0.947192 |
| Delay | 2015-04-01 | 131 | 40 | 0.996196 | 0.981983 | 0.923423 | 0.992048 |
| Delay | 2015-04-07 | 131 | 8 | 1.089437 | 1.035902 | 0.938495 | 1.035902 |
| Delay | 2015-04-10 | 159 | 13 | 0.700761 | 0.695717 | 0.553050 | 0.778167 |
| Delay | 2016-05-13 | 159 | 5 | 0.390232 | 0.453233 | 0.206340 | 0.453233 |
| Median | 2014-04-16 | 56 | 6 | 0.030815 | 0.039025 | 0.418686 | 0.068119 |
| Median | 2014-04-24 | 57 | 4 | 0.000400 | 0.000011 | 0.019698 | 0.000011 |
| Median | 2014-04-29 | 55 | 2 | 0.304207 | 0.262661 | 0.402810 | 0.346209 |
| Median | 2015-03-02 | 56 | 10 | 0.041101 | 0.037606 | 0.007972 | 0.034959 |
| Median | 2015-03-19 | 52 | 8 | 0.008862 | 0.007863 | 0.009246 | 0.007863 |
| Median | 2015-03-26 | 52 | 12 | 0.194875 | 0.167860 | 0.211169 | 0.171039 |
| Median | 2015-03-31 | 68 | 4 | 0.012559 | 0.028341 | 0.013841 | 0.009888 |
| Median | 2015-04-01 | 55 | 10 | 0.025492 | 0.012609 | 0.011901 | 0.012609 |
| Median | 2015-04-07 | 55 | 5 | 0.054604 | 0.038061 | 0.168264 | 0.063560 |
| Median | 2015-04-10 | 57 | 8 | 0.019668 | 0.025707 | 0.019698 | 0.027623 |
| Median | 2016-05-13 | 57 | 3 | 0.009470 | 0.001667 | 0.019698 | 0.001667 |

## What survives?

Delay improves on H in the date-only check. The gain shrinks to
.000944 when wearers are excluded and reverses with unit exclusions.
On 26 March 2015 (S19A rows 1843, 1845, 1846), H predicted .736
and C −.533 against a log wait of 1.048. Restricting to agreeing
annotations changes the U comparison back to a smaller loss with
the cue. The training median beats both fits in either sample.
Isolate, Switch, Pair, Pulse and Maximum likewise lose to at
least one control under a purged split. For Pair only four test
cases remain on common coverage. For Switch no common date has
variation in both quantities. These failures cannot establish
absence of a biological effect.

Median improves on every comparator under both exclusions and
agreement, with positive gains after every single-date omission.
On 31 March 2015 (rows 2078–2080), however, C increased the U
probability from .222 to .337 for a negative answer. Only four
dates jointly vary in cue and answer against the required five.
The flag is a deterministic transformation of timing. A gain over
a linear model can reflect a nonlinear decision boundary. Earlier
May results in T-992 remain negative on the full May 23 pool.
Seek new dates with linked roles, click-level labels and pulses.

A separate implementation enumerates the 838 task examples from
the same parsed observations, checks cue and outcome values and
uses independent blocking and dual ridge for 399 held-date fits,
including agreement checks. It shares the raw parsing and timing
feature matrix. Losses and slopes agree within 1e−9. No change
to the planned tests. The six-character comparison was added
to diagnose recording labels, without changing selections.
