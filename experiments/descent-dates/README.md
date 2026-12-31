# T01 · Can the paired descent test detect a difference?

**Field feasibility.** [The two-tag timing audit](links.md) found room
for four same-direction comparisons on one date before checking movement,
both with the original 97 links and with 122 from the later list. The
original movement screens left zero pairs. The calculation below asks
what would happen if new recordings did supply enough pairs.

[Question guide](../../theories/current/dive-intention.md) · [Paired descent](../../theories/current/paired-descent.md)
· [#14](https://github.com/DenisSergeevitch/whales2human/pull/14)
· [Plan](plan.md) · [Code](audit.py) · [All 34 cases](results.csv)

**Recommendation.** Before spending new recordings, decide whether the
claim needs a win on every day or an improvement on average. For the
second question, do not carry the former rule forward unexamined. This
synthetic calculation changes no field result. The original comparison
had zero matched pairs, so changing the score could not rescue it.

## What could the actual dates support?

[Recount both tables](support.py) from the repository root with
`python3 -I experiments/descent-dates/support.py`. Expect 6 eligible openings
with zero possible pairs and 85 under relaxed gates with at most seven.

This is a post hoc arithmetic check of the [published coverage table](../../theories/current/paired-descent.md#what-did-the-two-tag-requirement-leave-out).
It uses no new recordings and does not change the calculation below.
On 29 April 2014, 19 March 2015 and 31 March 2015 the original eligible
fast/slow counts were 0/1, 1/0 and 0/4. Even ignoring all other matching
restrictions, each date contributes at most the smaller of those counts.
That gives zero pairs.

Now allow the original authors' one-second timing uncertainty on the
other tag, even without a second mark. Their upper counts become 0/5,
7/39 and 0/34. Of 85 potentially eligible openings, at most **seven
pairs on one date** could be formed without reuse. This still misses
ten pairs on three dates, even before checking for starts.

The [separate motion scan](../paired-time-plan.md) considered hypothetical
openings between the first and last matched starts. At both tested spans
(0.4 and 0.8 seconds), neither tag on 19 March had a qualifying run.
Only two dates could contribute a positive contrast in that scan. If
March 19 supplied pairs, it could at best tie. If it supplied none, only
two dates would remain. This limit applies to the reported spans, clock
alignment, recording intervals and gates. It does not cover every possible
duration. Both exercises leave the original result inconclusive.

## Why an extra date can hurt

Suppose each date supplies four matched pairs of openings. For each
pair, independently, let the chance of a new descent be 20% after the
fast opening and 10% after the slower one. These are invented risks.
The fast count beats the slow one on 44.14104% of dates, ties on
39.57352% and loses on 16.28544%. A 0–0 day alone has probability
(0.8 × 0.9)⁴, about 27%.

The [parent plan](../paired-descent-plan.md#challenge-the-explanation)
requires a positive difference every date. With four pairs per day,
any positive date is ahead by at least 25 percentage points. Three such
dates guarantee at least three starts, twelve pairs and the required
ten-point mean. So for D ≥ 3 the exact chance of passing is 0.4414104
raised to D. Five more independent days multiply it by about 0.0168.

More generally, with independent dates and positive-day probabilities
q₁,…,qᴅ, the pass probability is at most their product. A single day with
few matched opportunities can limit the result. The bound holds even
when pairs on the same day are dependent. It need not hold when days
are dependent. The equal-day mean condition can further reduce success
with more than ten pairs per date.

## Exact synthetic pass rates

Each entry is a percentage of **all** outcomes, including inconclusive
ones in the denominator. The comparator retains the observed ten-point
minimum and all support checks. It replaces the daily veto with a
one-sided exact sign test at 0.05 across independent dates. A tie stays
in the mean and drops out of the sign count. Both rules were specified
before calculation. Slow risk is 10% throughout this table.

| Dates × pairs per day | Fast risk | #14 pass | Sign rule pass | Inconclusive for both |
| --- | ---: | ---: | ---: | ---: |
| 5 × 4 | 20% | 1.6758% | 1.6758% | 4.7032% |
| 9 × 4 | 20% | 0.0636% | 13.1733% | 0.0710% |
| 10 × 4 | 20% | 0.0281% | 15.5695% | 0.0232% |
| 10 × 4 | 10% | 0.0000663% | 1.2782% | 1.0684% |
| 10 × 4 | 30% | 0.6487% | 46.1137% | 0.000237% |
| 20 × 4 | 30% | 0.00421% | 84.5504% | <0.000001% |

**Trade-off.** False passes also rise under the independent 10% null.
With ten dates, the sign alternative still misses most of the modeled
doubling. With four perfectly dependent copies of each day's pair its
pass probability falls to 1.31% for that doubling. The 9-date row loses
one date from ten. No date has extra weight. Even with many dates, a
cutoff at the true average itself can prevent high sensitivity.

**A separate counterexample.** Let each date have either four fast-only
or four slow-only starts with equal probability, independently across
dates. The population contrast is zero. Three dates pass #14 in 1/8
of trials. This is also the smallest possible one-sided tail from
flipping three nonzero date effects. The original screen did not claim
a 5% test. The sign comparator cannot pass with only three dates.

## When sign and average effect disagree

The [frozen synthetic extension](sign-null-plan.md) uses ten independent
days with four valid pairs each. In the zero-mean asymmetric case,
80% of days have one fast-only start (+25 percentage points).
The remaining 20% have four slow-only starts (-100 points).
Each date supplies the same number of comparisons.

| Synthetic distribution | True mean difference | #14 pass | Sign rule pass |
| --- | ---: | ---: | ---: |
| Fair +25 and -25 point days | 0 points | 0.0977% | 1.0742% |
| +25 and -100 point days, 80% positive | 0 points | 10.7374% | 37.5810% |
| +25 and -100 point days, 75% positive | -6.25 points | 5.6314% | 24.4025% |

All trials reach the support gates. The sign screen passes with nine
or ten wins in the asymmetric cases. Nine wins and one loss give a
sample mean of +12.5 points and a one-sided sign probability of
11/1024 under fair signs. For the zero-mean asymmetric case the actual
chance of nine or ten wins is 3670016/9765625. The contrast is between
the two null hypotheses. When the population mean is zero, the signs
can still favor fast openings. Adding an observed mean cutoff leaves
the average-effect false-pass fraction at 37.5810% in this example.
The fair-sign calculation keeps its usual meaning under fair signs.

A count by binomial mass and an exhaustive tally of all 1,024 day
vectors agree on all three cases. See [exact results](sign-null.txt)
and [code](sign_null.py). These are counterexamples about synthetic
day distributions. The field contrast in #14 remains inconclusive.
A design for a positive mean needs an error check for that estimand,
including cases where large and small day effects have different signs.

## Same 40 pairs, different chances of passing

Assume a 20% chance of a new descent after a fast opening and 10%
after a slower one, independently for every trial. This synthetic
calculation starts with ten dates of already matched opportunities.
It keeps the [published gates](../paired-descent-plan.md#challenge-the-explanation)
and the [allocation plan](unequal-plan.md) fixed.

| Allocation | Pairs | #14 passes per 100,000 trials | Sign screen pass | Inconclusive |
| --- | ---: | ---: | ---: | ---: |
| 10 dates of 4 | 40 | 28.082 | 15.569% | 0.0232% |
| 5 dates of 1 and 5 of 7 | 40 | 0.991 | 12.017% | 0.0232% |
| Remove one date of 4 | 36 | 63.618 | 13.173% | 0.0710% |
| Remove one date of 7 | 33 | 1.788 | 7.904% | 0.1620% |

These rates are exact probabilities shown rounded. The first two rows
hold both total pairs and days fixed. The deletion rows have different
sample sizes. Removing a large day also removes a possible veto.

A day with just one pair wins only when the fast opening has a start
and the slower one has none, with probability 0.2 × 0.9 = 0.18.
Four and seven pairs give 0.4414104 and 0.55458987898752. Even the
smallest daily win clears ten points at these sizes. Multiplying the
daily probabilities therefore gives the full #14 pass probability.
With five sparse dates, the chance falls by a factor of 28.3.

**The weighting can decide the outcome.** Give each seven-pair day one
fast-only start and let every other pair have zero starts. The five
positive dates and five tied dates give a one-sided sign tail of 1/32.
The equal-day mean is 1/14 (7.14 points), below the ten-point gate.
Pooling all pairs gives 5/40 (12.5 points), above it. The original
rule also requires every day to win. Pooling would give dense dates
more weight and would change the question. In the unequal 40-pair
scenario above, the sign screen passes only under pooling in 0.193%
of trials and only under equal-day weighting in 0.000128%.

The [full table](unequal.csv) includes the zero and twenty-point
contrasts. Rates use all trials. The final two columns give the
probability of passing the sign screen exclusively under each weighting.
[Two calculations](unequal.py) agree exactly. One propagates daily
counts. The other enumerates multisets of day differences within each
group, counts their possible orders and verifies the sign tail by
enumerating fair sign patterns. Use blinded counts per date to assess
a new design. The original field study yielded zero matched pairs.

## What to do with new recordings

Keep the original outcome and report it unchanged if replaying #14.
For a new average-effect question, first get blinded counts of matches
per independent encounter, including sparse dates. Simulate the full
selection and matching steps, dependence, uncertain timing and lost
coverage. Freeze one decision rule and its error criteria before
scoring. The sign comparison requires fair independent signs under its
null. It checks consistency of direction plus observed magnitude and
can mislead about the mean under heterogeneous effects. The example
does not establish the needed number of dates or a replacement test.

## Replay

From the repository root, using Python 3.10+ and the standard library:

```sh
python3 -I experiments/descent-dates/audit.py > /tmp/descent-dates.csv
diff -u experiments/descent-dates/results.csv /tmp/descent-dates.csv
python3 -I experiments/descent-dates/crosscheck.py /tmp/descent-dates.csv
python3 -I experiments/descent-dates/sign_null.py > /tmp/descent-sign.txt
diff -u experiments/descent-dates/sign-null.txt /tmp/descent-sign.txt
python3 -I experiments/descent-dates/unequal.py > /tmp/descent-unequal.csv
diff -u experiments/descent-dates/unequal.csv /tmp/descent-unequal.csv
```

Expect no differences. A separate multinomial enumeration in crosscheck.py
checks both rules for nine cases and all 34 probability partitions.
CSV rates are fractions on [0,1] rounded to
12 significant digits. Computation uses integer weights. It tracks the
total count difference and positive and negative day counts. Separately
it propagates the probability of fewer than three starts. Any pass
already implies at least three starts. The code checks the primary
result by summing independent binomial counts and checks a small
dependent case by enumerating every possible sequence and sign flip.

The synthetic calculation uses the published rule by
@yes-i-like-pina-coladas with Codex,
pinned in the [plan](plan.md). The original study used [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
and [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture). The coverage check reuses the reported aggregates only. We did not
reprocess animal recordings, individual outcomes or external datasets.
