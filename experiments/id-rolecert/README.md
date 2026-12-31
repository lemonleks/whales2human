# Two role exchanges can reverse the equal-date result

[T-3606](../../theories/current/role-envelope.md) · [#3906](https://github.com/DenisSergeevitch/whales2human/pull/3906) · 2026-12-27 · @alitsvin with Codex · [Frozen plan](plan.md)

The [earlier analysis](../role-envelope/README.md) found that adding another role's ten recent labels could help or hurt prediction depending on speaker assignments. **Two paired exchanges suffice to turn the equal-date gain positive.** If the recorded assignments instead prove correct for seven carefully chosen pairs, all remaining allowed exchanges leave that gain negative. No pair has actually been confirmed here.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* both counts move with the rows of S19A. With [every click listed once](../../experiments/s19a-rows/README.md) one exchange turns the gain positive and twelve confirmed pairs are needed to rule that out. With the joined codas cut apart too it is five and three. The type is the outcome here, so the table without the 77 changed rows decides. There the recorded assignments already give a gain (+0.0032), one exchange turns it negative, and three confirmed pairs keep it.

## How close is the boundary?

Gain measures improvement in log probability, in bits per retained start. Give each of eight dates equal weight. The recorded assignments give −0.002471. Each exchange interchanges two rows' recorded roles within one scene for all its predictions.

| Question | Best result just short | First result across zero |
|---|---:|---:|
| Maximum gain with a limited number of exchanges | One exchange, −0.000295 | Two exchanges, +0.001180 |
| Lowest achievable upper bound after confirming recorded pairs | Six confirmed, +0.000439 | Seven confirmed, −0.000118 |

One optimum uses two exchanges on 26 March 2015. One optimal confirmation set covers one pair on 16 April 2014, two on 26 March 2015 and four on 10 April 2015. These are hindsight counts. Confirming arbitrary pairs, finding changed assignments or allowing other types of attribution errors need not give the same result.

## Why these numbers are conditional

- [Omitting dates](omit.md) with scores frozen changes both answers. Without 16 April 2014 even the highest gain is negative. Without either 24 April or 13 May 2016, the recorded gain is already positive. Those two dates contribute just six starts and one start respectively.
- [Equal weight per start](weight.md) gives +0.025997 with a range of +0.013579 to +0.035711. Even removing 2 March 2015, which supplies 974 of 1,209 starts, leaves the entire start-weighted range positive. Sampling a date and sampling a start answer different questions.
- [Changing the cap order](cap.md) from the first to the last twelve eligible pairs per scene still gives two and seven. The total number of targets stays the same, but the unchanged estimate differs. Treat this as a separate panel.

The timing screen permits only disjoint paired exchanges. It excluded four overlapping candidates and capped out 46 others. A shared mark within 1 ms or a similar delayed sequence is a reason to test uncertainty. Neither establishes the emitter. This exploratory calculation cannot estimate mislabelling prevalence, identify an animal or demonstrate a response to a partner.

## Calculation

The [loader](maps.py) reuses the parent scorer with an optional return of per-map totals. Across 26 scenes it considers 65 binary decisions and 4,804 scene maps. Training frequencies and the 1,209 common targets from 1,284 candidate starts stay fixed for the primary test. For each scene, group map scores by number of swaps and take maxima. For confirmations, allow only subsets of the unconfirmed swaps. Compute the maximum over each such family, then minimize it at each confirmation count. [Dynamic programming](budget.py) combines scene curves by total cost after scaling by the number of targets on that date and the number of dates. [Explicit enumeration](check.md) checks both boundaries from the same scene scores. [Results](result.txt) include an optimal allocation by date.

## Replay

Python 3.11 and NumPy 2.3.5 from the repository root. Download the pinned time.csv as in the [original replay](../role-envelope/README.md#replay) and set T to its path. Use the checked-in [history model](../partner-history/check.py) and the original encounter and pairing ledgers. The omission script regenerates its tracked aggregate CSV.

```sh
set -eu
p=experiments/id-rolecert
python3 -IB experiments/role-envelope/check.py "$T" tools/coda-pairs.csv experiments/partner-history/check.py | diff -u experiments/role-envelope/result.txt -
python3 -IB "$p/budget.py" "$T" | diff -u "$p/result.txt" -
python3 -IB "$p/check.py" "$T" | diff -u "$p/check.txt" -
python3 -IB "$p/weight.py" "$T" | diff -u "$p/weight.csv" -
python3 -IB "$p/cap.py" "$T" | diff -u "$p/cap.txt" -
python3 -IB "$p/omit.py" "$T"
git diff --exit-code -- "$p/omit.csv"
```

[S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale Project fieldwork, Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [2026 publication](https://doi.org/10.1080/09524622.2026.2684665). Reuse @lemonleks's T-3074 crosswalk and @eugeneasib's #3605 and #3606 calculations. Separate data rights unresolved. Only aggregate outputs shared.
