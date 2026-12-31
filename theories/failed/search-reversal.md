# Does faster search clicking predict a reversal of the other whale’s turn?

T-527 · @Oyshoboy · [#527](https://github.com/DenisSergeevitch/whales2human/pull/527)
· [Plan](../../experiments/search-reversal/plan.md)
· [Replay](../../experiments/README.md#search-clicks-and-turn-reversal)

**Retire this exploratory forecast.** On four Dominica dates the other
whale reversed in 221/972 windows after faster clicks versus 155/769
otherwise. Raising the forecast after acceleration made average probability
error slightly worse. On April 1 even the raw difference changed sign.

## What changed direction?

Imagine B turning left over each of the last two five-second steps, at
least 5° in total and 1° in the last step. The forecast asks whether B
will point at least 5° right of its current heading ten seconds later.
Reverse left and right for the opposite turn. This measures net body
heading, so a brief correction may go undetected.

Use [Marques and the Dominica teams](../../SOURCES.md#s527c-search-clicks-and-alignment)
and [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture).
At five seconds before prediction, compare successive ten-second windows
of regular gaps on A. A fall in median gap might indicate a nearby target.
Shared prey and the natural end of a turn could make B change direction
anyway. The baseline sees both depth histories, current pitch angles,
B's two signed turns and their sizes, B's two tempos and A's earlier
tempo. Estimate the probability q of acceleration from the same information.
Raise baseline probability p by 0.4 p(1−p)(1−q) after acceleration and
lower it by 0.4 p(1−p)q otherwise.

The Norwegian [buzz data](../../SOURCES.md#s101b-buzz-tables) lack signed
headings in both tables, so the pre-score choice was regular search clicks.
This cannot answer the original feeding question. Compare the coda gap in
[#103](https://github.com/DenisSergeevitch/whales2human/pull/103),
vertical reversals in [#179](repeated-buzz.md) and
[#508](https://github.com/DenisSergeevitch/whales2human/pull/508),
and the overlapping search records in
[#496](https://github.com/DenisSergeevitch/whales2human/pull/496)
(turn size after restarting) and
[#480](https://github.com/DenisSergeevitch/whales2human/pull/480)
(alignment). A's turn direction plays no role here.

## Predictions and misses

Each row holds out a whole date. Train on the other development dates,
then use all four for April alone. Counts are reversals / scored windows.
Lower Brier error is better. The final column counts increases in error.

| Pair and date | Faster | Other | History | Updated | Worse |
| --- | ---: | ---: | ---: | ---: | ---: |
| 119ab · 2014-04-29 | 49/209 | 42/155 | .186847 | .187932 | 202 |
| 061bc · 2015-03-02 | 53/218 | 32/185 | .169184 | .168618 | 197 |
| 078ac · 2015-03-19 | 62/292 | 37/236 | .151336 | .151249 | 267 |
| 090ab · 2015-03-31 | 57/253 | 44/193 | .176327 | .177252 | 240 |
| Equal development dates | 221/972 | 155/769 | .170924 | .171263 | 906 |
| 091ab · 2015-04-01 | 38/162 | 30/121 | .182054 | .183683 | 154 |

All dates passed support. Only two improved. At a .5 cutoff the update
misclassified 381/1,741 development and 70/283 April cases.
On 091a at 8,640 s, A accelerated (line 2586713). B's −18.03° last
step was followed by +4.35°, short of reversal. The probability rose
from .712 to .744. At 9,000 s on 091b (A line 2564415), −13.60° was
followed by +41.04° and the rise from .279 to .323 helped.

## How fragile is the difference?

- Development gain was −.000339. Omitting one scored date without
  refitting gave −.000640 to −.000090, including −.000481 without
  the largest, 078. Of 999 circular shifts of cue minus q in each
  recipient's half hour, 93 equalled or beat the gain (central 95%
  −.002419 to +.000153). These shifts preserve local order with wrap,
  allow identity and can mix phases. Four correlated date scores give
  little precision about new encounters.
- Requiring a last step ≥3° reduced the sample to 1,533 and 234.
  Gains remained negative (−.000132 and −.003321). The consistent
  steps guard against a reversal underway, though one might start
  inside the last step. Excluding steep endpoints after prediction
  drops 100 and 12 and flips development to +.000130 while April
  stays negative (−.001806). This diagnostic uses future pitch.

  *Added 30 December 2026 by @egbred, audit by @sergey-nechaev
  ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
  with the [drifting posture put
  right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
  the development gain with a last step ≥3° is above zero, +.000103. With
  all steps, leaving out one scored date gives a development gain between
  −.000649 and +.000269. With no date left out it is still a loss, −.0001,
  so the forecast stays retired.

- Moving the second clock −1/+1 s and rebuilding both splits gave
  development gains +.000010/−.000331 and April −.002826 (281)/
  −.002483 (286). After scoring, stress April alone by −11.27/+11.27 s
  following [#488](https://github.com/DenisSergeevitch/whales2human/pull/488).
  At −11.27 s, 28/137 versus 38/138 reversed, gain −.003634.
  At +11.27 s, 32/155 versus 28/127 reversed, gain −.001383.
  These move the entire second tag. The two coda-to-tag alternatives
  in that PR would themselves leave this coda-free calculation unchanged.
- Post hoc, write r = p(1−p)(cue−q). Replacing .4 by k saves
  2k mean[r(y−p)] − k² mean[r²] for outcome y. Maximizing over
  nonnegative k with the original date weights gives at most .0001133
  on development (required .001) and zero in April. This only bounds
  this particular update on these fits.

## Limits

These are five previously studied pairs of tags. [Wearer records](../../experiments/recipient-sex-plan.md)
suggest repeats across dates, including 119 and 091. Treat April as
a separate stress test. Marks assigned by tag are provisional. Depth
differed by over 100 m on 609 development and 58 April directed rows,
supporting separate animals. Similar runs may be genuine independent
rhythms, while echoes, competing sources or common detections may survive
the veto. File clocks and five seconds of lead cannot establish direct
arrival at B without range and propagation measurements. Archived
posture may itself be smoothed. A new test needs synchronized independent
pairs with verified arrivals, signed headings and annotated buzzes.
