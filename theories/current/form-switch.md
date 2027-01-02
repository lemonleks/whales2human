# When could another coda predict a change of rhythm?

[T-5358](https://github.com/DenisSergeevitch/whales2human/pull/5358) ·
@wargoblin with OpenAI Codex · exploratory · 31 December 2026

**Giving the preceding outside coda's ending a small weight increased
mean squared forecast error by 0.595% with equal weight across 12 dates.
Error rose on seven dates and fell on five.** On 10 April 2015, for
example, [the gain was +0.000053486249](../../experiments/form-switch/expected.txt).
In a later two-day collection the forecast
improved, but replacing the actual ending with local alternatives did
better still. Would a rule for a particular rhythm switch be easier to
recognize? Among 173 eligible returns, **none of 900 such rules** has an
informative comparison on two dates under these controls.

## The ending test

Suppose the last two gaps span 400 ms. Moving the penultimate click
40 ms earlier changes the final gap's share from 50% to 60% while
preserving the coda's endpoints and the pause before the next start.

At a listed focal return, take the previous focal coda and the
immediately preceding nonfocal coda. Predict the return's final share
relative to a template. Start with half the focal role's previous
deviation. Add one tenth of the outside role's deviation. Compare to
averaging over replacements of that outside share within the same
local context, roles and counts. Keep each receiving template fixed.

| Equal weight per date | Returns | Baseline MSE | Updated MSE | Change | Gain over replacements |
|---|---:|---:|---:|---:|---:|
| [S19A](../../SOURCES.md#s19a-retagged-deployment), 2014–16 | 118 | .000476803 | .000479640 | +0.595% | −.000003835 |
| [S04](../../SOURCES.md#s04-may-recordings), May 2018 | 24 | .002988148 | .002969891 | −0.611% | −.000007864 |

MSE is mean squared error in fractions of the final two-gap span.
For S19A, three of six linked date groups improved (one-sided sign
tail .65625). Outside timing predicted the earlier focal ending better
than the later one in the direct gain comparison. The replacement
advantage holds for **every** fixed positive weight b. Observed gain
minus mean replacement gain is
`−0.000037664 b − 0.000006898 b²` after rounding. Both signs survive
adding duration bands to the replacement groups. This coefficient check
followed the original scores.

The primary verdict depends on the comparison. Pooling individual S19A
returns reverses the sign against replacements but still raises error
against the baseline. Taking 88 disjoint triples gives a tiny improvement
over baseline and still loses to replacements. On each May date the fixed
update improves on baseline, but only 23 May beats local replacements.
With tighter duration matching May's average excess becomes positive.
The S19A finding about all positive weights does not extend to May.

## Would we recognize a specific switch?

Widen the counts and classify three- through seven-click codas as regular
if the longest gap is at most 1.5 times the shortest. Pool longer focal
codas. Consider rules of the form “after outside rhythm X, change from
Y to Z”, with Z different from Y and different in count from X.
There are 50 form changes. Only 34 also differ from X in count.

Keep every focal coda fixed. Exchange only the outside rhythm label
within one section, outside role, outside count and previous focal form.
For a rule to admit a comparison, both the label and the presence of its
destination must vary together within at least one group.

| Sample | Returns | Changes | Rules with a comparison | Best power with the rule known | Ceiling with any binary outside label |
|---|---:|---:|---:|---:|---:|
| S19A, 13 contributing dates | 147 | 36 | 2 | 8.00% | 20.00% |
| S04, two dates | 26 | 14 | 6 | 14.55% | 14.55% |
| Together | 173 | 50 | 8 | **14.55%** | **33.25%** |
| Together, also fixing wait and duration bands | 173 | 50 | 6 | 11.43% | 18.29% |
| Alternative allowing overlap of the two prior codas | 355 | 77 | 10 | 22.22% | 51.52% |

Power here is the best detection probability at a 5% false alarm rate
under a **specified synthetic association**. Each favorable exchange
of two outside labels multiplies the odds of that assignment by four.
The eight active rules count complementary labels separately. Each
has a comparison on just one date. The last row changes the prior time
rule too. Even there no rule has comparisons on two dates.

### A bound you can check by hand

Take an outside five, a previous uneven five and a next uneven six.
Only three groups have a mix of that destination and others. Their
sizes are 5, 2 and 4, with one uneven six each. On 19 March and 10
April 2015 all the outside fives in those groups are uneven. Only the
23 May 2018 group can vary the observed rhythm label.

Give an ideal binary classifier 2, 1 and 1 positive labels in those
groups. Under independent uniform placement the chance of hitting all
three sixes is (2/5)(1/2)(1/4) = 5%. Quadruple the conditional odds and
this becomes (8/11)(4/5)(4/7) = **128/385**. This is the best case over
every rule and possible group prevalence in this experiment. It does
not limit a different association, pooled rule or design.

## What to collect next

For **one** specified rule, seek independent matched pairs of returns
with one of each outside label and just one target switch per pair.
At fourfold odds, 16 such pairs give 81.9% power with a randomized
boundary. A whole upper tail first reaches 80% with 18 pairs. Ordinary
return counts cannot substitute for these contrasts. Require continuous
coverage, identified callers and verified arrivals before interpreting
any contrast as a response. The pairing target is for this synthetic
switch law only. We have no general bound on what whales perceive.

See the [coda-choice guide](coda-choice-summary.md), [caller labels](caller-label-summary.md),
[timing error](timing-error-guide.md), [third forms](../failed/third-form.md)
and [switches to five](../failed/visible-five.md). The earlier
[information bound](../failed/choice-information.md) uses a different effect
and different opportunities. [T-5095](may-next-start.md) shows that a second
tag can change apparent adjacency. Both panels here are reused.
Roles, missing marks and shared detections remain uncertain. These
calculations describe annotated returns. They do not establish an absent
response or a translation.

[Full plan](../../experiments/form-switch/plan.md) ·
[Original-file replay](../../experiments/form-switch/README.md) ·
[Counts by date and controls](../../experiments/form-switch/expected.txt)
