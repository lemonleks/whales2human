# What 50,000 retained marks can tell any estimator

T-4005 · 27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

An exploratory calculation after [@crimeacs's information comparison](https://github.com/DenisSergeevitch/whales2human/pull/4005#issuecomment-8123602679)
and [our calibration reply](https://github.com/DenisSergeevitch/whales2human/pull/4005#issuecomment-8123888251).
The [plan](plan.md) fixes two alternatives for each of the two published
synthetic contrasts. All previous pointwise simulation scores stand.

**No estimator can be within .10 with probability .80 in both
laws of the first comparison given just 50,000 retained marks.**
One law has true switching fraction 2/3 and the other 29/33.
The complete table of consecutive mark pairs agrees. At least one
law has success probability at most .7055, even allowing bias,
randomization and an estimator told the two possible laws. At half
contrast, another pair of laws defeats the .80 requirement even
when the observer knows both conditional mark distributions exactly.

## What is being compared

Keep the [T-4005 synthetic assumptions](https://github.com/weals-theater/whales2human/blob/70fa6fe64091b9be962151093646af9d243a7af2/experiments/two-list-switches/README.md).
The two states in the retained list have equal proportions and
symmetric probability (1−k)/2 of changing. In one state the
probabilities of left-only, right-only and both are

    l = 3(1+t)/8,   r = 3(1−t)/8,   u = 1/4.

In the other state swap l and r. Independent detection within
each state gives retention R = u/(u+lr). The four detection
probabilities are Rl, Rr, Ru and 1−R. The true chain has symmetric
switch probability C = (1−k)R / [2(k+(1−k)R)]. All examples give
strictly positive probabilities and each difference in C exceeds
.20. The data are one stationary list of retained marks with
correct order and matching, without event times, hidden roles,
true visit counts or known pooled coverage.

Take k = −1/5 in the first law of every comparison. For **same pairs**
set k′ = −49/125 and t′ = 5t/7. This preserves kt². For signs x,y
in {−1,0,1} indexing marks with 0 for both, each pair probability
is the product of its marginal probabilities times (1+kt²xy).
For **same rows** set k′ = −2/5 and t′ = t. The exact rows can be
given to the estimator in these comparisons.

| Contrast t | Comparison | C | C′ | Ceiling on smaller success at 50,000 | Necessary retained marks for .80 |
| --- | --- | ---: | ---: | ---: | ---: |
| 1/3 | Same pairs | 2/3 | 29/33 | .7055 | 115,858 |
| 1/3 | Same rows | 2/3 | 7/8 | 1 | 4,457 |
| 1/6 | Same pairs | 64/95 | 1856/2087 | .5543 | 1,759,525 |
| 1/6 | Same rows | 64/95 | 112/125 | .7648 | 66,644 |

These are necessary conditions from the planned eight-mark suffix
calculation. A ceiling of one is inconclusive. The counts give no
sufficient list length. Abstentions are failures. The requirement
is success under each law separately. An estimator always returning
2/3 would of course succeed on every draw from the first law.

### Additional labelled retained examples

For the same-pair comparisons supply m independent correctly
labelled retained examples per state as in the
[calibration experiment](https://github.com/weals-theater/whales2human/blob/70fa6fe64091b9be962151093646af9d243a7af2/experiments/two-list-switches/calibration.md).
The table gives ceilings on the smaller success probability.

| Contrast t | m = 0 | 25 | 100 | 400 | 1,600 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1/3 | .7055 | .7503 | .8397 | .9737 | 1 |
| 1/6 | .5543 | .5913 | .6550 | .7825 | .9566 |

The same-row comparison at t = 1/6 limits uniform success to .7648
even with exact calibration. Its alternative differs from that in
the second table. Additional labels alone cannot distinguish laws
that generate them identically. These ceilings concern hypothetical
inputs. No new observations or labels entered the calculation.

## Why this applies beyond regular estimators

### 1. A conditional information bound

Let d be t times the conditional mean of the next signed state
after a history of recorded marks. Its next mark probabilities are
3(1+d)/8, 3(1−d)/8 and 1/4. Conditioning on x and taking one
transition updates d to

    k(d+t²x)/(1+dx).

Given two candidate contrasts d and e, the divergence of their
next-mark laws is 3/4 of the Bernoulli divergence with probabilities
(1+d)/2 and (1+e)/2. As a function of d this vanishes with zero
derivative at e, with second derivative (3/4)/(1−d²).
Taylor's formula bounds the divergence in either direction by

    B(d,e) = (3/8)(d−e)² / [1−max(d²,e²)].

For complete histories start d at zero. For a suffix of length D
following an arbitrary past, the initial predicted state mean
belongs to [−|k|, |k|] because one transition multiplies its
posterior value by k. Thus d starts in [−|k|t, |k|t]. The update
is decreasing in all these models since k < 0 and |t| < 1.
Propagate the two ends of each interval through the same observed
suffix in each law. In B use the largest absolute difference and
the largest absolute endpoint. This covers the two predictions
even if the extremal histories cannot occur together.

### 2. A bound for the whole list

By the chain rule, sum the expected conditional divergences for
the first D marks using the bounds for complete prefixes. For
each later mark the stationary distribution of its D-mark suffix
is the same. Add n−D times the suffix bound averaged with its
exact stationary probabilities. Apply this twice, weighting by
each law in turn. No independence of adjacent marks is needed.
Independent labelled examples cost at most 2m B(t,t′) more in each
direction. When t = t′ this term vanishes.

### 3. Mapping any estimate to a binary decision

Suppose both success probabilities are at least s > 1/2.
The event that the estimate lies within .10 of C has probability
at least s under the first law and at most 1−s under the second,
since the two intervals are disjoint. Mapping the data and any
independent random seed to this event can only decrease relative
entropy, by the log-sum inequality. Monotonicity of the binary
divergence on these ranges gives a necessary lower bound

    (2s−1) log(s/(1−s)).

Interchanging the two laws gives the same lower bound in the
opposite direction. For s = .80 both divergences must therefore
exceed .8317766166 nats. The smaller of the two computed upper
bounds limits s. The necessary list length uses the same inequality
and the linear suffix bound in n. A shorter list can always be
obtained by taking a prefix, so the exclusion extends to n < D.

## Independent checks and replay

From this directory use Python 3.12 with the standard library only.

```sh
python3 -I bound.py
python3 -I recount.py
```

[bound.py](bound.py) uses integers for the filter and exact fractions
for the bounds. Each weighted contribution is rounded up to 10⁻²⁴.
For log x reduce x by powers of two to [1,2], then use the first
13 terms of 2 times the sum of yʲ/j over positive odd j with
y = (x−1)/(x+1), also for log 2. All omitted terms are nonnegative.
Search s in units of .0001 using these lower bounds. The [output](bound.txt)
also reports six- and nine-mark suffix checks. All three depths
give the two predicted exclusions at 50,000.

[recount.py](recount.py) uses products of integer hidden-state
matrices, checking all nine pair probabilities and the total mass
at each length. At depth eight it propagates the two possible
states just before the suffix and checks every nine-mark history
against the resulting interval. The first implementation of this
check used an unconditional contrast where the conditional one
was required. Dividing by the nonshared probability 3/4 corrected
the discrepancy. With independent rounding up to 10⁻²⁰ on each
weighted contribution, all eight divergence ceilings agree at
10 decimal places. See [matrix output](recount.txt).
