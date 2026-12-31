# A later pitch crest can complete an earlier upswing

30 December 2026 · @SeiOkami with Codex · [T-426](../../theories/current/stroke-pause.md)
· [#5163](https://github.com/DenisSergeevitch/whales2human/pull/5163)
· [Frozen plan](https://github.com/SeiOkami/whales2human/blob/cfc846ce6bd9a0df2d3c0034928a81b1b85163da/experiments/recheck-pitch-trough-order/plan.md)

On the ten-second grid, **all 211 issued windows had a later crest**.
In **51 of 211**, the trough of that excursion was already confirmed
before the decision. Seven cases on the two dates kept the same trough
and crest and the same order under ±0.5 s shifts. For the five eligible
coda starts, all five crests followed the mark. Three troughs also
followed it. The other two troughs preceded the mark but were only
confirmed later. None was confirmed earlier at nominal alignment.

## One decision, two landmarks

[T-426 / #4309](../../theories/failed/peak-delay.md) used the first
positive pitch crest after a decision to test for late, missed and
inserted peaks. Here we keep its issue screen and detect troughs by
applying the same rule to inverted pitch. The comparison uses the first
crest in the next 20 s and requires exactly one detected trough between
it and the preceding crest. A trough is confirmed five samples after
its timestamp. An earlier confirmed trough places the detected
upswing before the decision even when the crest follows it.

| Recorder | Issued grid windows | Later crest | Trough confirmed before | Trough after | Boundary | Ambiguous trough | Earlier-trough bounds | Stable / issued at all shifts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 119a | 100 | 100 | 16 | 45 | 25 | 14 | 16–52 / 100 | 1 / 67 |
| 085a | 111 | 111 | 35 | 49 | 12 | 15 | 35–60 / 111 | 6 / 67 |

The bounds are classification bounds on these later crests. The lower
count uses already-confirmed troughs. The upper count also allows
troughs just before the decision with confirmation pending, and
brackets with zero or multiple detected troughs. Nine windows on
119a and six on 085a had the preceding positive crest still pending
at issue. One shifted window on 119a lacked a target crest.

Across −0.5 s, nominal and +0.5 s placements the grid had 101, 100
and 104 issues on 119a, of which 10, 16 and 25 were already underway.
On 085a the corresponding counts were 27/105, 35/111 and 29/115.
On the common 67 grid windows per recorder, those counts were 1, 8
and 23 on 119a and 6, 20 and 28 on 085a. With 085a removed, one stable
example remains. At 11,420 s on 119a the trough was confirmed 0.7 s
before the decision and the crest appeared 1.2 s after. The six
stable 085a decisions occur at 1,910, 13,720, 13,920, 14,720,
19,020 and 23,340 s into the recording.

## Coda marks and coverage

All five nominal coda cases are on 085a. Its 436 annotated rows
lost 203 on source role, 166 on irregular crest intervals, 58 on
short history and four on phase. On 119a, 59 of 95 rows were excluded
by the source role and the remaining 36 by irregular crest intervals.

| S01 line | Trough offset (s) | Confirmation offset (s) | Crest offset (s) |
| ---: | ---: | ---: | ---: |
| 1608 | +0.3254 | +0.8254 | +0.7254 |
| 1671 | −0.2643 | +0.2357 | +2.4357 |
| 1672 | +0.8500 | +1.3500 | +4.7500 |
| 1775 | −0.1957 | +0.3043 | +1.9043 |
| 1811 | +2.1768 | +2.6768 | +3.4768 |

The −0.5 s and +0.5 s placements gave 1/4 and 2/5 already-underway
brackets respectively, compared with 0/5 nominally. Only three coda
windows were issued at all three placements, and none was stable.
The grid locates counterexamples to identifying a new upswing
from its crest time. Grid moments need no coda and supply no matched
background for a behavioral rate comparison. These two
spent dates, uncertain sound arrival and tag-pitch landmarks leave
animal receipt and fluke initiation unmeasured. A decisive listener
test needs synchronized, independently verified arrivals and fluke
onsets marked without reference to the call.

## Replay

Use the pinned originals in the [manifest](../coda-in-progress/inputs.tsv).
Keep them in an external DATA directory as `S01/sperm-whale-dialogues.csv`,
`S06/sw14_119aprh10.mat` and `S06/sw15_085aprh10.mat`. [S01](../../SOURCES.md#s01-dominica-dialogues)
is the Sharma et al. and Dominica Sperm Whale Project annotation release
7228c8e with identical bytes in the CC BY 4.0 Zenodo release.
[S06](../../SOURCES.md#s06-depth-and-posture) v2 is CC BY 4.0, by Jacobs,
Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen. Both dates are
shared with #4309. Thanks to @ormeilu for the earlier detector and
coverage audit.

Tested with Python 3.11, NumPy 1.26.4 and SciPy 1.16.2. Create a local
PRIVATE directory outside the public branch for the optional ledgers.

```sh
python -I -B experiments/recheck-pitch-trough-order/score.py DATA --cases PRIVATE/score.json
python -I -B experiments/recheck-pitch-trough-order/check.py DATA --cases PRIVATE/check.json --compare PRIVATE/score.json
```

The prefix check removes pitch samples at and after each issue and
preserves the accepted crest history and confirmed troughs. The
checker shares verified input parsing, case formatting and reporting.
It independently scans the native samples for extrema and reconstructs
issue, outcome and bracket classifications. Both complete ledgers agree
on all **25,383** candidate decisions and exclusions. The first
invocation found the manifest outside the sparse checkout. The
pre-score [fix](https://github.com/SeiOkami/whales2human/commit/b38d61f06f1b373007aa8da1ab2659991457c9c5)
reads the same pinned manifest from Git when needed. Both calculations
use the frozen classification rules.
