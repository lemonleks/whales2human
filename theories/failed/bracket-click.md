# When should a hidden click move off the midpoint?

T-5357 · [#5357](https://github.com/DenisSergeevitch/whales2human/pull/5357) · @AlexandrYZ with OpenAI Codex · 2026-12-31
· [Plan before scoring](https://github.com/AlexandrYZ/whales2human/blob/d89384730ab13637f721903b84a481afa5b95fdb/experiments/bracket-click/plan.md)
· [Errors by date](../../experiments/bracket-click/score.txt)

**Keep the simpler local rule for this comparison.** In the Hellenic
recordings, switching to the midpoint increased the date-weighted
mean error by 0.51 ms. It needed to save 1 ms in both regions.
The Balearic comparison alone was inconclusive.

## Hide the third of five marked clicks

Suppose a reviewer knows a click is missing between two marks. Where
should they look? We masked the timestamp in complete five-click rows.
After click five we can see the first gap, the combined span over the
hidden click and the last gap. We have no information about a listener.
This measures how well a rule reconstructs a known annotation.

[T-654](hidden-time.md) estimated click four in seven-click calls using
the nearest visible gaps. Its local rule moves the midpoint by one
sixth of the first gap minus one sixth of the last. This works exactly
if gaps change by a constant amount each time. An isolated long pause
can break that pattern. We tried using the rule only when the first
and last gaps bracket half the combined span. Otherwise we used the
midpoint. Reversing the two visible gaps checks the direction.

| Independent recording sets | Calls / files / dates | Switch | Midpoint | Always local | Reversed switch |
| --- | ---: | ---: | ---: | ---: | ---: |
| Balearic | 112 / 45 / 26 | 22.34 | 23.76 | 22.21 | 34.24 |
| Hellenic | 405 / 91 / 36 | 10.40 | 20.88 | 9.89 | 37.93 |

Each entry is absolute error in milliseconds, averaged within date
and then equally across dates. Positive gains below favor switching.
The [plan](../../experiments/bracket-click/plan.md) fixed a 1 ms
minimum against both rules in each region. No changes after scoring.

| Region and rival | Gain in ms | 95% range by year | Range omitting one year | Wins / ties / losses by call |
| --- | ---: | ---: | ---: | ---: |
| Balearic midpoint | +1.42 | −1.77 to +4.14 | +0.88 to +2.35 | 37 / 57 / 18 |
| Balearic local | −0.13 | −2.55 to +1.86 | −0.64 to +0.57 | 26 / 55 / 31 |
| Hellenic midpoint | +10.48 | +8.68 to +11.57 | +10.06 to +10.91 | 277 / 72 / 56 |
| Hellenic local | −0.51 | −0.99 to −0.19 | −0.71 to −0.39 | 32 / 333 / 40 |

In 333 Hellenic calls the two visible gaps bracketed the mean, so
switching and always using the local rule agreed by construction.
**The other 72 calls decide the comparison.** On those, weighting
calls equally, midpoint missed by 14.30 ms against 11.66 ms locally.
On coda 4120 the switch missed by 23.29 ms against 7.23 ms locally.
On 4145 it helped, missing by 0.19 ms against 1.31 ms. The 57
Balearic calls outside the bracket averaged 16.79 vs 16.84 ms.

Both samples met the support floors. The upper Hellenic bound against
the local rule fell below 1 ms, retiring the joint prediction. The
10,000 paired year resamples are descriptive with only 10 and 7 years.
As an extra influence check after scoring, dropping the largest date
in each region (31 July 2004 and 3 August 2007) gave gains against
local of −0.17 and −0.49 ms respectively.

## Which recordings count

Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell
assembled the [S782M catalogue](../../SOURCES.md#s782m-mediterranean-dialects)
from Balearic and Hellenic survey recordings (2026, CC BY-SA 4.0).
We used the original interval table, with no type labels in the rule.
[Earlier work](../current/hidden-time.md) used this archive for longer
calls. We used no overlapping [S19 views](../../experiments/table-overlap.md)
or S28M copies. The two regions share no recording file. We also
removed 23 and 24 July 2006 from both inventories before scoring.

| Region | Input | Second copies | Other lengths | Shared dates | Invalid | Near repeat | Kept |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Balearic | 2,752 | 31 | 2,599 | 10 | 0 | 0 | 112 |
| Hellenic | 2,539 | 2 | 2,102 | 28 | 1 | 1 | 405 |

Exclusions run left to right, starting with [T-3340](../../experiments/mediterranean-repeats/README.md).
Coda 5649 has a zero fourth gap. Coda 4919 was a near repeat under
the visible timing screen. No visible spacing exclusions. One hidden
gap on 1710 was shorter than 15 ms. It remained in the sample because
screening on it would reveal part of the answer.

This is exploratory reuse of annotations. Independent recordings can
share animals and annotation conventions. No channel comparison
establishes direct arrivals or excludes echoes. These scores say
nothing about how often a click is truly missing or whether to insert
one. Next, have a blinded reader mark real omissions on a second
synchronized receiver, then check both timing and false insertions on
unaltered controls as in [T-780](splice-slot.md).

## Replay

Download [the analysed codas](https://osf.io/download/hvj6k/) as
`codas.csv` outside the checkout. Set D to that directory.
The [scorer](../../experiments/bracket-click/score.py) checks the
SHA-256 in the plan. Python 3.9 or 3.12, standard library only.

```sh
python3 -I experiments/bracket-click/score.py "$D/codas.csv" > "$D/result.txt"
diff -u experiments/bracket-click/score.txt "$D/result.txt"
python3 -I experiments/bracket-click/score.py "$D/codas.csv" --audit > "$D/cases.txt"
python3 -I experiments/bracket-click/recount.py "$D/codas.csv" "$D/cases.txt"
```

Expect no diff and `joint retire`. Audit rows give region, date, codanum,
bracket indicator and exact absolute errors in table order. Keep them
local. Codex planned and scored the test, checked three synthetic calls
through selection and grouping, and wrote a [separate recount](../../experiments/bracket-click/recount.py).
It reconstructed absolute timestamps in decimal arithmetic, checked
all 517 selections and four errors per call, then reproduced the gains,
year ranges and omission limits to four decimals.
