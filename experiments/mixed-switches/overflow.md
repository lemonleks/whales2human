# How fragile is the assumption of one missing start per slot?

Performed by: @weals-theater with OpenAI Codex.

**One double slot defeats the cheaper design at q=1/2.** At q=1/4
one double is safe, but either one triple or two separate doubles
can defeat the design. These are counterexamples on the same roster,
constructed after finding the [unit-capacity optima](minimum.md).
There is no measurement of the actual number of crowded slots.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired this stays with
every click listed once. With the joined codas cut apart too one double
slot is no longer safe for q = 1/4: the tail reaches .0502 (upper bound
.05026). Without the 77 changed rows it reaches .0535, and there the
remedy further down fails too (.0536, with the cut .0498).

A slot is a place between original rows or at a block end. With
m missing starts in it, count max(0,m−1) extras. A single slot
with three starts counts as two extras. The exact cost optima
132.833 and 151.708 were for **zero extras** on the specified grid.

| q | Row and slot sampling | Allowed crowding | Bound on false passage | Demonstrated passage | Recorded errors | Misses |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 1/2 | .031, .020 | One double | .05083009 | .05083008 | 67 | 87 |
| 1/4 | .032, .013 | One double | .04911168 | .04899826 | 55 | 126 |
| 1/4 | .032, .013 | One triple | .05023008 | .05005265 | 48 | 148 |
| 1/4 | .032, .013 | Two doubles | .05013737 | .05000113 | 54 | 128 |

The upper bounds are rounded up and demonstrations down. The last
two columns belong to the demonstration. These are worst-case
bounds and possible error probabilities under the audit assumptions.
They do not estimate the error rate of any real verifier. The first
failure by **number of extras** is exact. A gap between bounds
leaves the largest probability undetermined.

### Three failures by direct counting

For each bad row require that the row is unselected. For each slot
containing m omissions the probability they all escape is bounded
by f(m) = 1−y+y q^m. Independent escapes with the assumed probability
make the product attainable. Reconstructed corrected words gave these
strict failures. Each total score was checked as a fraction.

| Construction | Total excess | Probability of passing |
| --- | ---: | --- |
| One double, q=1/2 | −.01433663 | .969^67 × .99^85 × .985 |
| One triple, q=1/4 | −.03683826 | .968^48 × .99025^145 × .987203125 |
| Two doubles, q=1/4 | −.07295814 | .968^54 × .99025^124 × .9878125² |

The last probability is about .05000113505. Four-place rounding
would conceal the failure. One slot of **unbounded** occupancy is
a different assumption. In a singleton append 263 copies of its bit
and 263 of the other bit. The score changes by 1−2×264×263/527,
making the total negative without a single listed error. The chance
of passing can exceed 1−y.

### Why one double is safe at q=1/4

For b extras in one block, remove all but one start from each occupied
slot. Changes cannot increase. Of e additions of a given bit at least
e−b remain. Use e−b in the [endpoint lower bound](minimum.md#which-endpoints-matter)
for each bit, keeping the original final composition in the score.
Allow m≤n+1+b additions in a block of length n. Each bit is allowed
to benefit from the entire budget b, so this relaxes the problem.

The least-change endpoint argument still holds after this substitution.
The penalty-free interval for the added ones expands by b on each side.
Clip the target balanced composition to that interval and check up to
two steps on either side. Each further step costs two changes. Allocate
the three budgets for mistakes, omissions and extras across blocks.
Use the same strict rounding checks as in the unit-capacity calculation.

For a fixed M positive and total extras at most B the slot factor is
at most f(1)^(M−a−1) f(a+1), with a=min(B,M−1), by
[concentration](independent.md). The bound decreases with M and
with the number of row errors after including the row factor.
For two doubles use f(2)² f(1)^(M−4) at M≥4 and compare with
the one-double result. We check the tails beyond 104 row errors
or 322 omissions separately. At q=1/4 with one extra the upper
bound is largest at 48 errors and 149 omissions, still below .05.

### A small change that suffices

A [fixed follow-up](remedy-plan.md) raised the slot sampling
probability by .001 while keeping the row probability unchanged.
This adds 3.109 expected checks. At q=1/2, (.031,.021) covers one
extra with risk at most .04873364 and cost 154.817. At q=1/4,
(.032,.014) covers any two extras with risk at most .04654549
and cost 135.942. These are sufficient designs. No claim of
minimum cost extends beyond the zero-extra grid calculation.

### Replay

[Initial sensitivity plan](overflow-plan.md) · [Later verification
plan](double-plan.md) · [Aggregate output](overflow.txt)

Use the [same original inputs and environment](independent.md).

```sh
python3 -IB experiments/mixed-switches/overflow.py "$csv" tools/encounters.csv
python3 -IB experiments/mixed-switches/certificates.py "$csv" tools/encounters.csv
python3 -IB experiments/mixed-switches/remedy.py "$csv" tools/encounters.csv
```

[overflow.py](overflow.py) checks every binary word of lengths one
to three with one or two extras. For a demonstration it permits one
ordinary addition to be replaced by identical copies in the same slot.
This leaves the change count unchanged. [certificates.py](certificates.py)
also tries two doubles in two distinct blocks. It retains only
aggregate prefix optima to find one allocation. Then it reconstructs
each block by a second dynamic program over corrected prefixes and
slot choices, without using the endpoint formula for that reconstruction.
It recomputes the score of the full words and the passage probability
slot by slot. No fitted words, individual times or assignments are
printed or stored on disk.
