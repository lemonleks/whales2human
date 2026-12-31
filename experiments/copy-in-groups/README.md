# How long does a decision to copy last?

[T-1443 result](../../theories/failed/wearer-heard-type.md#when-the-decision-lasts)
· [#2875](https://github.com/DenisSergeevitch/whales2human/pull/2875) · @weals-theater
· [First plan](https://github.com/weals-theater/whales2human/blob/a7d7b19db883ed8291b83162229bf5c0a4518b16/experiments/copy-in-groups/plan.md)
· [Plan with follow-ups](plan.md) · [Parent](../heard-type-audit/README.md)

**The 30% exclusion holds for the original independent decisions and
for short runs. It fails for one decision per tag or per group.** The
forecast itself still failed. These calculations investigate the model
behind the limit. None estimates how often an animal copies a call.

## What the table measures

In [S19A](../../SOURCES.md#s19a-retagged-deployment), take P, the last
call of the tagged whale, H, a completed call marked as another voice,
and X, the next marked call of the tagged whale. Predict the class of X
when it starts. There is no proof the whale heard H. Use #2709's fixed
cases, including its attachment and double-credit checks. Of 3,933 rows,
3,775 pass the input filter. Of 1,401 consecutive wearer pairs, 145 miss
the time window, 1,046 lack an eligible H and 55 have another mark in
the last half second. Of 155 left, four fail attachment and six have
disputed wearer credit. The [independent reader](second.txt) prints
the components before selection. The [exact output](exact.txt) names
the 18 tags on 12 dates that contribute cases. All dates have been used.
Repeated individuals and dates connect the tags into eight groups.
Some groups span different years.

For each stratum of one tag and one P class, shuffle the H labels
uniformly. Replace X with its assigned H when a switch is on. Every row
has probability q of replacement. Recount the X frequencies after
replacement. Sum the number of matches minus their expectation under
reshuffling within each stratum. The observed score is
79 − 74.708514 = **4.291486**. The earlier P matched X 114 times.
Of 65 disagreements between P and H, X matched H ten times.

Read the first numeric column below as the probability of a score at
or below 4.291486 if q is .30. A value at or below .05 excludes .30
by the parent rule. The second column applies a different, fixed cutoff
of 8.2079365079, trained on independent draws at q=.30, to fresh draws
at that same q. It shows how often this cutoff would wrongly reject a
true .30. It does not test coverage of refitting the procedure.

| How replacements are assigned | Lower tail at the observation | Rejection with the independent cutoff |
|---|---:|---:|
| Independent, 145 rows | .002876 exact | .04989 |
| Runs split by gaps over 20 s, 83 runs | .00878 | .08091 |
| Runs split by gaps over 60 s, 66 runs | .01309 | .09498 |
| One decision per tag, 18 tags | .26804 | .45690 |
| Beta mixture, within-group correlation .10 | .02673 | .13688 |
| Beta mixture, correlation .25 | .07898 | .23179 |
| Beta mixture, correlation .50 | .17220 | .33387 |
| One decision per connected group, 8 groups | .361585 exact | .47525 |

A run uses gaps between eligible X starts on one tag. The beta models
draw one probability per group, then use independent switches given
that probability. The extreme group model makes all or none of the
group copy. None of these durations or correlations was measured in
whales. The fixed cutoff rejects .30 in 99.873% of independent draws
at q=0 and in 85.622% at q=.10.

## Checks that could have overturned the result

* The independent boundary is about .211, as [previously estimated](../heard-type-audit/steady.txt).
  The grouped boundary is .635645 **in that extreme model alone**.
  Omitting any one group gives grouped tails .275371 to .525469 at .30.
  Removing the largest (56 cases on 2 March 2015) gives .275371.
* In 45 cases X also serves as a later P. The original experiment leaves
  P fixed when changing X. Greedily removing overlapping pairs leaves
  112 cases, 61 matches. Tails are .01559 independent and .379725 grouped.
  Labels can still move between different contexts. This is a table
  experiment, not a simulation of fully consistent call sequences.
* Omitting P from the shuffle gives 79 against 65.59. The independent
  simulations straddled .05 (.05011 and .05009). **Post hoc**, an exact
  calculation gave .050759. At precisely .30 it just misses exclusion
  in that model. The grouped value is .470183. Treat the independent
  value as a boundary case. A precise tail cannot fix model uncertainty.
* In the group model every switched group must match throughout. Two
  of eight do, one of them with the same class throughout and no leverage.
  The probability of at most two switches is .551774 at q=.30, an upper
  bound on the probability of at most two perfect groups. Even with a
  mismatch in every group, this particular check would need at least
  nine independent groups. Nine is no general sample-size recommendation.

## Why the result can change

For a group left off, count matches exactly. In a stratum of size n, let
a and b be counts of one type in X and H. The coefficient at k of that
type's polynomial is C(a,k) C(b,k) k!. Multiply the polynomials over types.
The resulting coefficient at k times (n−k)! counts labelled permutations
with k matches marked. Binomial inversion gives the number with exactly
j matches. Convolve these counts across off strata. For an on stratum,
every X equals its H and the score is n − sum(b²)/n regardless of order.
Sum the lower tail over all 256 group assignments with their Bernoulli
weights. All score comparisons use fractions. The grouped boundary uses
bisection. Turning on a switch cannot reduce the score.

A shortcut works for any such group experiment. The chance that **no**
group copies is .7⁸. In that event the score is at or below the observation
with probability .968578. Their product **.055837** already exceeds .05,
before counting any case where a group copies. Dropping the group that
always contributes zero strengthens this bound.

For independent switches, [a second program](independent_tail.py) holds H
still and permutes X, which has the same distribution under independent
replacement. It counts remaining X types and integer score contributions
weighted 7 to 3, then joins two sets of strata at the observed cutoff.
It checks total mass and a toy example against all orders and switches.

## Further challenges after seeing the result

[Outputs](challenges.txt) · [Rules and prior exposure](plan.md#25-december-after-the-planned-scores)

* A switch per calendar date gives .267493. This can split a returning
  animal. Restoring all original type labels gives 72 matches and .216609
  with group switches. Removing 21 H marks assigned to [ambiguous label
  2](../../theories/current/second-voice.md) in sw061b00 gives 68 matches
  in 124 and .356736. These checks keep the direction.
* In the primary shuffle the number of disagreements with P stays fixed
  per group. Forced copies among those 65 must number at most ten to fit
  the ten observed matches there. The probability of at most ten forced
  copies is .005231 under independent decisions, .055280 under the .10
  correlation beta model, and .371195 with shared switches. These are
  upper bounds for this separate count. Exceeding .05 loses the guarantee.
* **Even the same correlation can give different answers.** A group
  propensity of .05 or .51 (lower with probability 21/46), or .20 or
  .825 (lower with probability 21/25), gives mean .30 and variance .0525
  in both models. Both give correlation .25. With a fixed shuffle a
  mismatch gains 1 + f(X) − f(H) on copying, where f is the H frequency
  divided by stratum size. A match gains zero. Thus the score has the
  same mean and variance under both laws. The tails are **.10938 and
  .03027**. These examples followed a search starting at the endpoints
  (.12120 and .01995). **The split verdict fails without the largest
  group** (.11178 and .06152). Do not infer either law from the data.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the two tails
without the largest group are .10411 and .04996, so the split hangs on
the last digit. With the joined codas cut apart too they are .06557 and
.02947, and the split verdict stands without that group too.

## Replay

Use Python 3.12.16 and NumPy 2.3.5 for the recorded draws. The grouped
enumeration needs only the standard library. Keep the original
[Assayag, Gero, Paradise and Diamant table](../../SOURCES.md#s19a-retagged-deployment)
from the Dominica Sperm Whale Project outside the repository. The source
has no identified separate dataset licence. Only code and summaries are
shared. The [plan](plan.md#units-exclusions-and-split) pins both hashes.
Set S19A to that CSV path. No manual matching.

```sh
python3 -I experiments/copy-in-groups/exact.py
python3 -I experiments/copy-in-groups/exact.py "$S19A"
python3 -I experiments/copy-in-groups/simulate.py "$S19A"
python3 -I experiments/copy-in-groups/second.py "$S19A"
python3 -I experiments/copy-in-groups/independent_tail.py "$S19A"
python3 -I experiments/copy-in-groups/challenges.py "$S19A"
```

First expect exhaustive checks OK. Compare the rest with
[exact](exact.txt), [simulation](simulation.txt), [independent selection
and simulation](second.txt), [independent exact tails](independent.txt)
and [challenges](challenges.txt). Independent code reconstructs all 145
triples and all group expectations. Output group IDs 1–8 follow the first
retained tag in alphabetical order. Drop 0 keeps every group. Simulation
uses 100,000 tables per cell. Each line reports hits, proportion and
Wilson intervals at 95% and with a Bonferroni allowance for 100 proportions.
These describe sampling noise in the simulation only. One primary contrast,
no additional discovery tests. OpenAI Codex agents performed the analysis,
separate implementation, input audit and counterexamples. No human review
is implied.

For another experiment with the same score, pass lists of records with
fields tag, grp, P, H and X to `group_stats` one group at a time, then
pass their outputs to `polynomial` and evaluate `tail` at the desired q.
Keep each shuffle stratum inside a single switch group. Enumeration grows
as 2 to the number of groups. Do not apply this shortcut to a different
score without deriving its all-copy and no-copy distributions.
