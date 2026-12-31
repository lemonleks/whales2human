# A majority can throw away the evidence for a reply

[T-1268](../../theories/current/reply-clocks.md#what-if-a-marker-fails-for-a-whole-period) ·
[@Billibonk](https://github.com/Billibonk) with OpenAI Codex ·
[PR #5324](https://github.com/DenisSergeevitch/whales2human/pull/5324) · 31 December 2026

**No allocation of 80 synthetic exchanges to eight independent periods met
both targets with any of the three tests.** A vote per period kept false
alarms low, but could miss a response even when we planted one half the time.
These calculations test decisions about artificial timing. They cannot tell
us whether a whale answered.

[Power plan](power-plan.md) · [Earlier imbalance plan](plan.md) ·
[All rates](power.txt) · [Check](verified.txt) · [Replay](#replay)

## The example to check by hand

At the end of A's third call, ask whether B's next start will deviate from
its own rhythm in the same direction. A win means the two shifts agree.
A loss means opposite signs or a marked common shift. Zero deviation is a tie.
A strict majority requires **more than half of all exchanges** in a period
to be wins. Ties and losses therefore look identical to this rule.

| Synthetic study | Win | Loss | Tie |
| --- | ---: | ---: | ---: |
| B never follows, continuous uniform noise | 1/2 | 1/2 | 0 |
| B follows half the time, three-point noise | 1/2 | 1/4 | 1/4 |

In the second row, a follower wins with probability 3/4. A steady B wins
with probability 1/4 and ties half the time. The average win probability
is (3/4 + 1/4) / 2 = 1/2. Neither row has common shifts. Wins are independent
in both. **The entire sequence of win indicators has the same distribution.**
Any rule using only those indicators and fixed group sizes must give the
same rejection rate in these two cases, even with more observations.
This is a cross-noise comparison. It does not imply equality within one
calibrated noise law or for a test retaining all three outcomes.

This explanation came after scoring. An added equality assertion checked
every profile on replay. The planned tie diagnostic keeps wins and losses
distinct from ties. With eight equal periods, detection in the second row
rises from **0.58% to 44.08%** when a period needs more wins than losses.
It still misses 80%. Neither the decision rules nor the targets changed.

## What pooling costs

A separate hypothetical marker flags a shared timing shift before the
forecast. A flag counts against a reply. The marker is down for an entire
period with probability 1/5, independently between periods. Timing errors
remain independent. If every shift is shared and neither voice follows,
there are 16 missed shifts in expectation in every design. Under the
[pooled penalty in #5131](../reply-clocks/guard-plan.md), 48 or more
wins among 80 give a positive test in this tie-free case.

| Largest allowed period | Highest false alarm rate, all shared | Period sizes attaining it |
| ---: | ---: | --- |
| 10 | 0.0344% | 10, 10, 10, 10, 10, 10, 10, 10 |
| 52 | 4.7294% | 1, 1, 1, 1, 1, 11, 12, 52 |
| 53 | 5.0684% | 1, 1, 1, 1, 1, 11, 11, 53 |
| 73 | 19.6583% | 1, 1, 1, 1, 1, 1, 1, 73 |

These [earlier local results](results.txt) were disclosed before the new
power calculation. A long outage lets many shared shifts vote together.
The first possible violation at 53 is specific to this model. It gives
no safety threshold for recording dates. The independent-trial proof
in [#5131](https://github.com/DenisSergeevitch/whales2human/pull/5131)
still holds under its assumptions.

## How often did we detect a planted response?

Eight periods of ten. In the first two columns, B follows half the time
and is steady otherwise. In the mixed case B follows half the time, a
shared driver moves both voices one quarter of the time and B is steady
otherwise. The pair of columns for each case changes only the noise.

| Decision | Half, three-point | Half, uniform | Mixed, three-point | Mixed, uniform |
| --- | ---: | ---: | ---: | ---: |
| Pool all exchanges | 80.61% | 72.02% | 17.33% | 17.92% |
| First exchange per period | 8.98% | 13.50% | 3.32% | 5.49% |
| Strict majority per period | 0.58% | 24.41% | 0.23% | 2.29% |
| Diagnostic only, wins exceed losses | 44.08% | 24.41% | 4.51% | 2.29% |

The first two rules omit ties only inside the sign test. The last two
require seven positive periods out of eight, counting a tied period as
negative. With independent fair period votes this takes 9 of 256 possible
patterns. Empty studies count as failures to detect. Every study has a B3.
The full output includes a weaker quarter-following effect and empty rates.

## Can any allocation meet both targets?

For each profile require at most 5% false alarms in six null cases
(steady, half shared, all shared under both noise laws) and at least 80%
detection in **all four** target cases above. Take the smallest detection
rate for each profile, then the largest of those minima over all profiles.
This upper bound even allows profiles that fail false-alarm control.

| Decision | Profiles passing all null checks out of 225,132 | Worst false alarm | Best minimum detection | Pass both |
| --- | ---: | ---: | ---: | ---: |
| Pooled | 223,846 | 19.66% | 22.64% | 0 |
| First | 225,132 | 3.52% | 3.32% | 0 |
| Strict majority | 225,132 | 3.52% | 1.85% | 0 |
| Diagnostic only | 225,132 | 3.52% | 4.80% | 0 |

Neither maxima nor profile counts weight allocations by their prevalence.
In particular, the pooled 22.64% occurs at the unsafe 73-exchange extreme.
These are unconditional study probabilities under the stated assumptions.
No Monte Carlo draws, excluded studies, field error rates or confidence
intervals enter the calculation. The marker, noise laws and independence
between periods remain unvalidated. A mixed-case rejection by itself
cannot identify which mechanism supplied the wins.

## Replay

From the repository root with Python 3.12 and no third-party packages,
run the following. Expect three empty diffs. The full enumeration took
about a minute on the development machine.

```sh
set -eu
d=experiments/marker-block-sizes
tmp=$(mktemp -d)
python3 -IB "$d/audit.py" > "$tmp/results"
diff -u "$d/results.txt" "$tmp/results"
python3 -IB "$d/power.py" > "$tmp/power"
diff -u "$d/power.txt" "$tmp/power"
python3 -IB "$d/verify.py" > "$tmp/check"
diff -u "$d/verified.txt" "$tmp/check"
```

- [audit.py](audit.py) replays the prior all-shared search. It counts
  partitions a second way and checks the four boundary examples by direct
  convolution of period distributions.
- [power.py](power.py) enumerates unordered positive sizes. The coefficient
  of z^k in the product of (4 + z^size) divided by 5^8 is the chance that
  k exchanges fall in outages. For pooling, integrate the covered exchanges
  backwards from the sign threshold, then average over the k others.
  Period tests instead mix the two marker states inside each period and
  count zero or one negative periods. All decisions use integers before
  display rounding. The first six rows of [power.txt](power.txt) give the
  joint checks. Each later data row gives probabilities for empty tests,
  four reference profiles and both extrema with sorted witnesses.
- [verify.py](verify.py) derives signs from the timing intervals, enumerates
  all 256 outage patterns, separates nonzero counts by coverage and expands
  a full polynomial for period votes. It checks all four reference and
  both extremal rates in each of 48 rows at displayed precision, the
  aggregate witnesses and the pinned [parent output](../reply-clocks/guard.txt).
  It checks the reported witnesses, leaving the full new optimization to
  the primary enumeration. Both implementations were written by Codex.
  No independent biological or external review is implied.

Only project methods and the earlier synthetic summary were used.
[Source record](../../SOURCES.md#s5324m) · [Next test](../../theories/current/reply-clocks.md#what-if-a-marker-fails-for-a-whole-period).
