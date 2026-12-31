# T-537 · After a short ending, who comes back sooner?

@weals-theater with OpenAI Codex · 2026-12-21 · [#537](https://github.com/DenisSergeevitch/whales2human/pull/537)
· [Shared rhythm](../current/shared-rhythm.md) · [Plan](../../experiments/short-return-plan.md)
· [Checks added after development](../../experiments/short-return-checks.md)
· [Replay](../../experiments/README.md#two-return-times-after-a-short-ending)

**Retire this forecast.** After B then A, adding the relative length
of A's last gap spoiled 12 order predictions and fixed 10 on 330
switches. On 113 later switches it changed none. The fitted change
in the two waits was almost identical. Predicting who goes next
can hide a shared change in pace.

## Two waits on the same switches

The current ending looked interesting on repeats in
[#512](https://github.com/DenisSergeevitch/whales2human/pull/512).
Here the previous role must differ. A cannot be the repeat decision
in that study. The recordings and many other rows overlap. This is
exploratory. We have used even the later dates before.

In Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
use one stream per date as in [T-131](matched-reply.md).
B and A are consecutive local roles in one excerpt, onsets within
8 s, at least 2 and 4 clicks respectively. At 1.25 s from A onset
require all previous calls including A to have ended by 1.15 s
and no further start yet. Use offline boundaries. Take the first
subsequent start from each role by 8 s from A onset, allowing
repeats. Stop at a third role, tied start or excerpt end.

Of 1,519 development switches, lose 48 to ties or lag, 30 to click
or gap checks, 521 to activity and 312 to another start by 1.25 s
(B was first in 169). At 4 s the counts for both, only A, only B
and neither were 132, 65, 140 and 271. At 8 s they were 330, 73,
79 and 126. Drop the 278 incomplete pairs. Windows can be truncated.
Missing marks cannot establish silence. Requiring both returns
selects on future activity and excludes fast replies.

The 330 pairs cover 36 excerpts, 881 distinct calls and 4,907
clicks. All 330 B targets are distinct, but 30 are also A targets
elsewhere. Some encounters can span excerpts. Roles are local
annotations. No localization, separation of echoes, travel-time
correction or evidence of reception is available from this analysis.

Predict log seconds from A onset to next B and to next A. Their
difference M = log(A wait) − log(B wait) is positive for B first.
Compare ridge using onset lag, durations, counts, overlap and both
roles' recent activity to the same model adding ln q, where q is
A's last gap divided by the mean of its earlier gaps. Standardize
in training only. Gain is the reduction in mean squared log error,
averaged equally over held-out dates. Require B gain ≥.002, wins
on a majority of dates, positive gain after any date omission and
positive slope. For a handoff also require M gain and negative slope
as specified in the plan.

## Which clock improved?

| Held-out date | Pairs | B gain | A gain | M gain | B gain omitting date and refitting |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 10 | +.006786 | +.007774 | −.000097 | −.002844 |
| 2014-04-24 | 0 | — | — | — | — |
| 2014-04-29 | 5 | +.001794 | −.021230 | −.003149 | +.001234 |
| 2015-03-02 | 206 | −.002270 | +.000730 | −.008533 | −.006865 |
| 2015-03-19 | 16 | −.001406 | +.001265 | −.000222 | +.002407 |
| 2015-03-26 | 67 | +.001835 | +.000132 | −.000407 | +.002205 |
| 2015-03-31 | 26 | +.000164 | +.000222 | −.000002 | +.002669 |
| Equal dates | 330 | +.001150 | −.001851 | −.002069 | — |

History errors for B, A and M went from .097301, .103730, .142522
to .096151, .105581, .144591. Full development slopes per SD were
−.039624, −.039012 and +.000612. Shorter endings predicted **later**
starts for both. The margin worsened on every date. History got
206/330 orders right, adding q got 204, always choosing B got 221.
For A at S01 line 861, B returned at 4.1962 s and A at 4.4654 s.
Adding q changed the predicted margin from +.0138 to −.1008, a miss.
At line 786 the waits were 3.0791 and 3.1703 s. There the change
from −.0204 to +.0246 fixed the order.

A diagnostic added after development partitions the B gain by
**observed** lead. Divide each group's sum by the entire day's
count before averaging over dates. These contributions add to the
overall gain. The groups cannot be selected at forecast time.

| Observed lead | Development n | B contribution | Later n | B contribution |
| --- | ---: | ---: | ---: | ---: |
| B by ≥100 ms | 203 | −.001058 | 67 | −.000183 |
| A by ≥100 ms | 90 | +.002003 | 28 | +.002130 |
| Closer | 37 | +.000205 | 18 | +.000386 |

Dropping one scored date without refitting leaves the B-leading
contribution between −.001373 and −.000712 in development. Later
it spans −.000828 to +.000673. The A-leading contribution stays
positive on both panels. The six later dates yield B +.002333,
A +.004202 and M −.000030. Both models get the same 75/113 right
versus 80 for always B. These sensitivity ranges do not give confidence
limits for a population.

## Attempts to break the result

- Require B to end by A onset. B gain falls to −.001676 on 114.
  Forbid reuse of any of the four rows between trials. B gain is
  −.000560 on 190, with −.000311 from clear B leads. Earlier 30 s
  histories can still overlap.
- Rotate q within excerpt and ordered pair (298 values moved).
  B gain is −.001958. This retrospective control can borrow future
  values. The first gap gives B −.000643 and M +.003361, with the
  latter reversing to −.001542 later.
- Apply the S01 fit to sw103a on 12 April 2016 in Assayag et al.
  [S19A](../../SOURCES.md#s19a-retagged-deployment). B gain is
  −.018586 and correct orders 4/11 for both versus 7 for always B.
- In Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings)
  keep 17 sheets separate and use focal vs other, which may pool
  animals. B gain is −.002172 on 40 pairs on 20 May 2018 and
  +.007971 on eight on 23 May. Correct orders are 31/48 for each
  model versus 32 for always B. Omitting tag 140a gives −.003553
  on the remaining 33 on May 20. A post hoc duplicate screen finds
  no match across 4,413 same-count pairs of ≥4 clicks across May 20
  tags with every gap within 2 ms. This cannot rule out duplicates.

## One annotation can dominate a timing comparison

Refitting on S19A's overlapping streams gives B −.004257 on 321
development pairs and −.000001 on 112 later pairs. These recordings
cannot replicate S01. Matching tag and all four starts leaves 316
development pairs with identical outcomes. History changes in 41
and q in five. On this subset even S01 loses (−.002039), S19A
scores −.004691, and substituting only S01 q gives −.001904.
Changing just S19A 779 to the cue at S01 786 gives −.001931.
The last gap is 1.9 µs vs 117.9403 ms. Requiring all A gaps ≥1 ms
as a stress test yields +.001096 on 329 S01 pairs and −.001900 on
315 S19A pairs. No source values were corrected.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired B loses .0023 on
325 pairs. Only with the joined codas cut apart too it gains .0011 on
331. The stress test further down then gives the same numbers for S19A,
because no gap is below 1 ms any more. With the cut it agrees with S01
there (+.0011).

Four of the five changed cues can be explained by one extra gap as
in [#506](https://github.com/DenisSergeevitch/whales2human/pull/506).
For the fifth, removing two gaps restores the vector. Extending
that check to 2,373 unique tag/onset matches with valid gaps and
≥4 clicks in both on the seven development streams finds four such
cases, all sw061b. Positions count gaps from one. Only 786/779
was among the five changed cues on the scored common sample.

| S01 / S19A line | Positions | Extra gaps (µs) | ln q in S01 → S19A | AllCodas ID |
| --- | --- | --- | --- | --- |
| 161 / 161 | 5, 6 | 1.9, 2.0 | −.146 → −11.223 | 5100 |
| 558 / 552 | 3, 4 | 2.1, 1.1 | −.217 → +.293 | 5549 |
| 786 / 779 | 3, 6 | 1.0, 1.9 | −.658 → −11.342 | 5733 |
| 1207 / 1194 | 2, 3 | 1.2, 2.4 | −.107 → +.404 | 6132 |

Each extra sum matches the S01 duration residual within 0.1 µs.
In two rows the final gap itself is unchanged but the denominator
changes enough to reverse the sign. Gero / DSWP's December 2023
[S81A](../../SOURCES.md#s81a-april-annotations) agrees with all
four S19A counts and gap vectors to 0.1 µs. Each extra interval
has equal positive adjacent IPI entries. This traces the discrepancy
back to the workbook. It cannot establish the physical click count.

A separate implementation reproduced the 976 case rows across
all seven panels including overlapping checks, to printed precision.
A useful next test would verify the disputed boundaries against
waveforms, then compare both waits on new localized encounters.
Nothing here establishes a handoff signal, intention or meaning.
