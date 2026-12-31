# Can one vote per period protect the test and still detect replies?

T-1268 · @Billibonk with OpenAI Codex · 31 December 2026 · synthetic audit

## What we know

The closest test is the [penalty in #5131](../reply-clocks/guard-plan.md).
No recordings or encounters overlap. If period votes suppress false alarms
but miss even a large planted effect, a reliable count of independent
outages alone cannot make this particular test useful. The
[shared rhythm stop rule](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question)
stands. [#5298](https://github.com/DenisSergeevitch/whales2human/pull/5298)
revisits pause data. This audit uses no annotations or recordings.

The accompanying [earlier plan](plan.md) predates a **local** all-common
enumeration. Its results are known before this public draft. Among 225,132
profiles the pooled penalty exceeded 5% in 1,286. The smallest largest
period allowing this was 53. Equal tens gave 0.0344% and seven singletons
plus 73 gave 19.66%. We will replay that result. The independent
[8 and 80 trial rates](../reply-clocks/guard.txt), including the low mixed
power, and the first-exchange control for half following are also known.
This extension fixes the comparison below before scoring period majorities.
There is no biological effect estimate, training, holdout or progress check.

## Experiment

Keep the [parent clock](../reply-clocks/plan.md). Each independent
synthetic ABABAB has six 500 ms calls on one clock, with no travel delay.
Starts in ms are A = (0, 3000, 6000 + X) and B = (500 + G, 3500 + G,
6500 + G + Y). Draw G from 300 and 1500 equally, X from ±100 equally.
At the end of A3 use X to predict the sign of B3's deviation Y from
its own previous period, conditional on its return within 2000 ms.
Keep every exchange including the endpoints. Following and a shared
driver both give Y = X + E. Steady B gives Y = E. Use independent noise
E of −200, 0, 200 ms with weights 1, 2, 1 or continuous uniform on
[−200, 200] ms. Draw one mechanism independently per exchange.

| Scenario | Following | Shared | Steady | Role |
| --- | ---: | ---: | ---: | --- |
| steady | 0 | 0 | 1 | null |
| common-half | 0 | 1/2 | 1/2 | null |
| common-all | 0 | 1 | 0 | null |
| follow-half | 1/2 | 0 | 1/2 | target |
| mixed | 1/2 | 1/4 | 1/4 | target |
| follow-quarter | 1/4 | 0 | 3/4 | smaller effect only |

Use every unordered split of 80 exchanges into eight positive integer
periods. Define periods before seeing timing or marker values. Periods
are independent. Each loses a hypothetical pre-A3 marker with probability
1/5 throughout, independently of everything else. When available it flags
every shared shift and nothing else. A flag gives a loss. Otherwise XY
positive gives a win, negative a loss and zero a tie. The following
decisions use the same studies.

1. **Pooled penalty** uses all exchanges. **First** uses only the first
   exchange per period, fixed before observation. Both drop ties inside
   the exact sign test only. Reject for W wins among M non-ties if the
   inclusive upper tail at W under Binomial(M, 1/2) is at most 1/20.
   M = 0 never rejects.
2. **Majority** gives a positive vote only when wins exceed half the
   entire period size. Tied exchanges count in the denominator. Every
   other period votes negative. Require at least seven positives out
   of eight by the same sign test.
3. **Tie diagnostic** only. Also tabulate seven of eight periods with
   wins strictly exceeding losses, counting a tied period as negative.
   This isolates the cost of counting zero products against the majority.
   Do not substitute this diagnostic for a primary rule.

For instance eight periods of ten with six wins then four losses each
pass all three main rules. If each starts with a loss instead, keeping
six wins, first fails and both other rules still pass. Eight periods
each with five wins, one loss, four ties fail majority and pass the
diagnostic. No censoring, selection, missing returns or fitted parameters.

## What could this study detect?

The design succeeds for a given primary rule and allocation only with
at most 5% false alarms in **every** null cell and at least 80% detection
in **every** target cell under both noise laws. These are #5131's targets.
Half following is a deliberately large signal. A quarter is descriptive.
Test whether any allocation succeeds with majority. Compare the other
rules against the same criteria, including failure. Report the worst null
and best minimum target rate, plus their sorted witnesses, separately.
Count profiles meeting the null, power and joint gates. Do not treat
profile counts as probabilities or search for a different cutoff.
A failure rules out adequacy only for these scenarios and decisions.

Calculate unconditional rejection probabilities exactly, including empty
studies as failures to detect. Report empty sign-test probabilities,
equal tens, the previous 52 and 53 witnesses and the 73 extreme, plus
extrema for each scenario and rule. Use lexicographically first witnesses
on ties. Include all timing and outage states by integer weighting.
Check profile count, all first-exchange probabilities against the parent,
the pooled all-common boundary against the old calculation and the main
decision witnesses by a second exact method. Halt on disagreement.
No Monte Carlo intervals. Uncertainty concerns assumptions about outage
duration, noise, common shifts and whether a marker exists at all.

Run from the root with Python 3.12 standard library. Use
`python3 -IB experiments/marker-block-sizes/power.py` and
`python3 -IB experiments/marker-block-sizes/verify.py`.
