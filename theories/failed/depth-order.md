# T01 · Does a call that speeds up predict a deeper listener?

**Knowing which half of a five-click opening was quicker did not improve
the forecast of another whale's recorded depth.** Mean squared error rose
0.31% on seven Dominica dates and 5.16% on one separate date. The two
fitted models agreed on up versus down in all 371 cases. Retire this
update. The result concerns movement recorded on a tag, conditional on
the other-voice labels. It leaves [dive initiation](../current/dive-intention.md)
open.

@venglov with OpenAI Codex · [Plan](../../experiments/depth-order-plan.md)
· [Development and lock](../../experiments/depth-order-lock.md)
· [Recording audit](../../experiments/depth-order-audit.md)
· [Replay every case](../../experiments/README.md#five-click-order-and-listener-depth)

**Tried on planted answers, 25 December 2026:** this test [mostly rejects the idea even when every whale answers with a move of ordinary size, so the rejection reads as "not shown"](../current/which-no.md) ([#2818](https://github.com/DenisSergeevitch/whales2human/pull/2818)). The result below is unchanged.

## What could the third click add?

Imagine five clicks with the same four gaps. Put the longer gaps first
and the middle click falls late, leaving two quick gaps. Reverse that
order and the middle click falls early. We expected a later middle click
to predict greater downward movement. [F02](descent-command.md) gives a
reason to doubt the interpretation. Both apparent listeners had tilted
down before the new call. A shared dive phase might explain the rhythm
and the wearer's next move.

At the first 10 Hz sample at least 1.5 s after onset, forecast the change
in depth between one-second medians ending then and five seconds later.
Positive means deeper. Compare repeating the preceding five-second change
with two ridge regressions. Both use the same history of depth, speed,
tilt and marked calling plus the four gaps **sorted by duration**. One
adds the first half's duration minus the second half's, divided by their
sum. That captures the position of click three. It ignores swaps within
either half.

## How far did the wearer move?

Mean squared error in m², lower is better. Each date contributes equally
to development error. The last column counts individual errors that fell
or rose with order.

| Date | Tag | Cases | Repeat | History + sorted gaps | Add order | Helped / hurt |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 7 | .22519 | .19971 | .20528 | 1 / 6 |
| 2014-04-24 | 114b | 7 | .12884 | .14017 | .13743 | 4 / 3 |
| 2014-04-29 | 119a | 18 | .27563 | .09175 | .08945 | 10 / 8 |
| 2015-03-02 | 061b | 178 | .20111 | .22676 | .22920 | 62 / 116 |
| 2015-03-19 | 078a | 28 | .11428 | .13333 | .13134 | 15 / 13 |
| 2015-03-26 | 085a | 45 | .08923 | .10061 | .10196 | 20 / 25 |
| 2015-03-31 | 090a | 66 | .14554 | .18638 | .18744 | 24 / 42 |
| **Development** | | **349** | **.16855** | **.15410** | **.15458** | **136 / 213** |
| **2016-04-12** | **103a** | **22** | **.20981** | **.21797** | **.22922** | **4 / 18** |

Hold out whole dates, grouping 078a and 085a because they share a wearer.
All six wearer groups and the separate date cleared the minimum counts
and variation. The seven-date fit had the expected positive coefficient
(+0.02364 m per training SD). It was frozen for 103a. The forecast needed
a 2% improvement on **each** sample. Neither improved. These observations
were previously studied for other questions. This is exploratory. The
six [spent F04 dates](../../experiments/README.md#which-recordings-count)
stayed out.

### Could a smaller adjustment work?

Let h be the forecast using history and sorted gaps, and d the change
from adding order. Expand the date-weighted mean of (observed − h − s d)².
The difference from history alone, rounded in m², is

| Sample | Extra squared error at multiplier s |
| --- | --- |
| Seven dates | 0.00031289 s + 0.00017019 s² |
| Separate date | 0.01079857 s + 0.00045535 s² |

Both terms are positive at every positive scale. Even with hindsight,
**the best single nonnegative multiplier is zero** on each sample.
This bound applies only to rescaling these particular corrections.

### What challenges that conclusion?

- **One busy date.** Removing 2 March and refitting gave a 0.94% loss.
  The seven date deletions ranged from a 0.98% loss to a 0.75% gain.
  The small development difference can change sign. Flipping the six
  wearers' contributions gave 43/64 results at least as favorable.
  The folds share training data, so this is descriptive uncertainty.
- **Shared activity.** Rotating gap ranks inside five-minute tag blocks
  while retaining each call's own four durations did as well in 269/999
  draws (plus-one tail .270). 340/349 calls had a block neighbor. The
  cue also failed to help predict the five seconds ending before onset
  (losses 0.40% and 0.10%). On 132 and six cases with preceding descent
  ≤0.5 m and pitch ≥−5° at issue, errors rose 0.05% and 6.20%.
- **Different openings.** In a post hoc count the second half was shorter
  in 317/349 development cases and only 5/22 on 103a. The refit shifted
  all 22 predictions shallower. Adding order changes the other coefficients
  too. Omitting each occupied five-minute block on 103a in turn left losses
  of 4.29–5.97%.
- **Motion had often begun.** The five-second changes just before onset
  and at issue both had the same sign as the subsequent change on 325/349
  and 21/22 cases. Repeating the previous change got the sign right on
  329/349 and 22/22. Each fitted model got those counts too. Their 20
  shared direction misses were S19A rows 3554, 335, 339, 688, 840, 908,
  1414, 1539, 1542, 1556, 1564, 1582, 1592, 1628, 1638, 1780, 1917,
  1945, 1965 and 2212. This post hoc count includes tiny movements.
- **Tag attachment and alignment.** Keeping only windows that stayed
  deeper than 5 m for 35 s left 296 and 19 cases.
  Mean squared error rose .12296 → .12321 and .16782 → .17744 m².
  Moving the sensor windows half a second earlier gave losses of 0.61%
  and 5.82%. Moving them later saved **0.028%** in development and lost
  **6.97%** on 103a. The [clock audit](../../experiments/depth-order-audit.md)
  explains why those stress tests cannot certify attachment or arrival.

## Who clicked and who moved?

[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) supply
retagged Dominica Sperm Whale Project calls. Development required a unique
matching opening and nonwearer role in [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues).
Their team used direction, delay, frequency and pulse spacing among other
evidence. These annotations reuse recordings. [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
supply the putative wearer's 10 Hz pressure and pitch.

| Selection in order | Development | 103a |
| --- | ---: | ---: |
| Annotated starts (available marks including repeated times) | 2,462 (14,007) | 134 (659) |
| Wearer calls | 955 | 47 |
| Missing or out-of-range five-click opening | 292 | 44 |
| Competing marks through issue | 674 | 13 |
| Additional earlier copies | 0 | 0 |
| Additional S01 exclusions | 0 | unavailable |
| Insufficient history or beyond release cutoff | 13 | 0 |
| Missing follow-up among those left | 0 | 0 |
| Within six seconds of a retained decision | 179 | 8 |
| **Scored** | **349** | **22** |

All 13 history exclusions were on 106a (seven contracting, six other).
Deleting post-issue marks changed no classification in 1,594 incoming
candidates, selected row or retained history feature. [#169](listener-clock.md)
documents incomplete long rows and sub-sample gaps. We counted available
intervals only, including zeros for competing marks. The lack of a mark
cannot establish silence. The 20 ms minimum internal gap cannot rule out
echoes. The labels are local and retrospective. Direct paths, hearing,
the sender's movement and an individual recipient remain unverified.

Dropping four-gap lookalikes on other tags left 288 development decisions
and a 0.92% loss. The complementary [source audit](../../experiments/depth-order-lock.md)
found 73, 10 and 183 links at peak offsets against 2, 0 and 0 across the
respective 20 displaced bins. Only 15 forecasts had a unique, clean
counterpart credited to that tag's wearer. Eight came from 119a, one from
078a and six from 090a. Seven improved, eight worsened. Date-mean error
rose .09316 → .09460 m². Similar rhythms and uncertain paths can still
mislead. No pair supports a claim about an identified listener here.

For example, S19A **3511** matched focal row **3606**. The second half
was shorter. The wearer moved 0.685 m deeper after already gaining
0.898 m in depth. The forecast went from +0.754 to +0.756 m, further
from the observation. At **3514** (counterpart **3609**) a similar
opening moved the estimate from +0.644 to +0.642 m, closer to +0.635 m.
On 103a, **3119** yielded +1.554 m against +0.330 from history and
+0.311 with order.

## Recount and next test

Codex chose the question, recorded the plan and ran the scorer. A second
calculation by the same agent used decimal times and augmented least
squares. It matched all 371 rows and ticks and reproduced every printed
forecast and squared error within 0.000000001. It recovered the curves
above from losses at scales −1, 0 and 1 on the same recordings.

Seek fresh synchronized tags with independently located senders and
prior movements of both animals. Match both gap orders at the same
dive phase before a new tilt. Score the frozen rule before interpreting
any apparent response.
