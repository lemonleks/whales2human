# T01 · The descent was visible ten seconds before the clicks

The same opening appeared on two tags. In 24 of 25 fast openings the
potential listener was moving down soon afterwards, compared with 4 of 72
slower ones. **In every one of those 28 cases, it was already moving down
at least ten seconds before the first click.** All 28 occurred on 31 March
2015, during just four excursions on one of the tags.

Can the opening predict a **new** descent? In the [planned test](../../experiments/paired-descent-plan.md),
only one fast and five slow openings qualified. None led to a sustained
descent. **Inconclusive.** No date offered both speeds of call after
screening. The [caller result](../../discoveries/dive.md) stands and
[the recipient question](dive-intention.md) stays open.

[Time and direction with the original credits](../../experiments/descent-dates/links.md) allow
at most four comparisons, all on 31 March, even with 25 additional
directed links from [T-3074](../../tools/coda-pairs.md). [Excluding both
disputed calls](../../experiments/descent-dates/links.md#does-a-disputed-caller-change-the-maximum)
leaves that limit unchanged. The movement screens still leave zero. For new recordings, [check how often a tied
day blocks the comparison](../../experiments/descent-dates/README.md).

[Allowing either wearer on disputed links](../../experiments/descent-dates/roles.md)
could raise the timing maximum to 18 pairs on three dates. Both possible
comparisons on 19 March require the same fast call, 1350/1501. With
its original role and outcome that date could at best tie. This is a
post hoc restriction on the test. No new movement match is claimed.

## One revealing pair

[W02](../../discoveries/dive.md#the-five-trips-that-matter-most) includes a
trip where the fast opening correctly forecast a long absence but the
caller's speed fell short of the cutoff. The second tag offers another
view. One second before each first arrival, both animals were about 47 m
deep and pointed steeply down.

| [S01](../../SOURCES.md#s01-dominica-dialogues) row | Provisional role | Depth | Downward speed | Pitch |
| --- | --- | ---: | ---: | ---: |
| 2472 | Caller on 090b | 47.13 m | 0.86 m/s | −83.9° |
| 2184 | Listener on 090a | 47.03 m | 0.97 m/s | −86.4° |

The listener had already passed the 0.9 m/s threshold. This opening could
not have initiated that movement if the two records are aligned correctly.
W02 asked about the caller's next 20 minutes. Here we ask about movement
on the second tag over the next 30 seconds.

## What counted

We used [Sharma et al. dialogue annotations](../../SOURCES.md#s01-dominica-dialogues)
and [Jacobs et al. pressure and pitch](../../SOURCES.md#s06-depth-and-posture).
This is an exploratory reanalysis of seven development dates. It overlaps
[#1](https://github.com/DenisSergeevitch/whales2human/pull/1) and
[#2](https://github.com/DenisSergeevitch/whales2human/pull/2). Here we
require two views of the opening and both movement histories. No later
dates or training fits enter the test.

1. On 13 tags, 3,030 annotations contain 17,053 click marks and 2,697
   openings with at least four positive initial gaps. Compare first four
   gaps across tags on the same day. Require each to agree within 2 ms
   and the first-arrival offset to fall in the unique most populated
   one-second bin with at least five matches. Of 283 candidate pairs,
   four lacked an anchor and six were outside the winning bins. The 273
   retained pairs were one-to-one. The 20 displaced bins per anchored
   tag pair combined held two matches. The peak was selected on these
   data. This comparison checks linkage, without providing a p-value.
2. Following W02, provisionally treat local role 1 as the wearer.
   Exclude 45 pairs with two wearer credits, 114 with neither and 17
   with a competing mark within 2 ms. No remaining tempo conflicts or
   missing sensor windows. Each of the 97 links counts once. Use each
   tag's own arrival time to index its movement trace. We cannot verify
   the source, rule out reflected paths or establish that a whale heard it.
3. At click five on the potential listener's tag, forecast a descent
   after a fast opening (<500 ms from click one), otherwise no descent.
   Require a run of 50 samples at ≥0.9 m/s beginning in the next 30 s,
   with speed measured over the preceding five seconds at 10 Hz. A run
   can be part of an ongoing descent. The broad count below includes
   those continuations.
4. For the planned onset test, exclude 68 links deeper than 10 m during
   the opening. Among the rest, 18 were already too steep or fast by
   click one and one crossed the veto during the opening. Remove four
   overlapping 35 s windows. All 24 excluded fast calls were deep and
   already moving. The [plan](../../experiments/paired-descent-plan.md)
   gives the exact gates and the intended comparison on both tags'
   previous depth, pitch and speed.

| Date and tags | Linked before role checks | Broad fast | Broad slow | Eligible fast | Eligible slow |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 · 119a/b | 74 | — | 0/21 | — | 0/1 |
| 2015-03-19 · 078a/c | 11 | 0/1 | 0/3 | 0/1 | — |
| 2015-03-31 · 090a/b | 188 | 24/24 | 4/48 | — | 0/4 |
| Total runs / openings | 273 | 24/25 | 4/72 | 0/1 | 0/5 |

A [source-label audit](paired-descent-sources.md) found the same sole
wearer credit for all six forecasts in the S19A annotation export.
Both exports reuse the same recordings.

The only eligible fast prediction, rows **1350/1501**, was a false alarm.
[PR #2](https://github.com/DenisSergeevitch/whales2human/pull/2) examined
[the same opening on 19 March](https://github.com/astandrik/whales2human/blob/911282e4b4a132d8d80845d9e12f89f3ae1a86d7/theories/current/one-minute-departure.md#a-fast-opening-on-two-tags).
On the potential listener's tag (078c, row 1501), the first five clicks
spanned 327.47 ms. Downward speed peaked at 0.135 m/s over our next 30 s,
below the 0.9 m/s threshold. In #2's 60 s test the same wearer reached
only 1.44 m. The [paired-depth analysis](convergence.md#the-opening-that-changes-the-answer)
in [#49](https://github.com/DenisSergeevitch/whales2human/pull/49) found
the gap between the two depths shrank by 1.368 m between seconds two
and seven. The possible caller's rise accounted for 1.358 m of that
change. All three tests share this one opening.

There is a timing puzzle in that same call. The tags disagree on
the total click count (nine and ten). To check a mark beyond the
four gaps used for matching, subtract S01 row 1501 from 1350 in
`ICI5` and `ICI6`, then multiply by 1,000 for milliseconds.
The gap to click six differs by **+1.6645 ms** and the next by
**−1.6785 ms**. The span from click five through seven differs
by only **−0.0140 ms**. One displaced mark could produce that pattern.
It takes the audio to distinguish a marking difference from a different
sound path. This retrospective check leaves the forecast at click five
unchanged.

The five correct slow forecasts were 3517/3422, 2156/2441, 2171/2456,
2182/2470 and 2210/2498. There were no missed onsets. With zero matched
pairs, the planned rate difference and date sign test are undefined.
Tightening gap agreement to 1 ms leaves 94 directed links and the same
six forecasts.

## Can movement alone explain the apparent success?

We specified the [additional checks](../../experiments/paired-descent-checks.md)
after seeing the first replay. On the 97 links, speed ten seconds before
click one classified all 28 runs and all 69 non-runs correctly. The slowest
positive was moving down at 0.925 m/s then, the fastest negative at
0.577 m/s. Across the intervening ten seconds every positive stayed above
0.9 m/s. Depth at click one ranged from 48 to 243 m for the positives.

- Speed one second before and at click one also scored 97/97. Opening
  tempo scored 92/97. Besides the fast false alarm it missed four runs
  after slow openings, rows 2480/2192, 2483/2195, 2484/2196 and 2553/2265.
- Keeping just the first deep opening per listener excursion gives 11/11
  from speed one second before and 10/11 from tempo. These can still be
  two views of the same dive. Grouping all positive windows by visits to
  the top 10 m lasting five seconds on 090a gives 8, 12, 4 and 4 windows.
  Drop 31 March and there are **zero runs in 25 links**. A precision estimate
  treating calls as independent would be misleading.
- Shifting both sensor traces by one second either way gives 0/6 or 0/7
  eligible onsets. Reversing all roles gives 0/4 with no fast opportunities.
  Including the 17 competing marks gives 0/8. All three checks leave the
  onset comparison without enough evidence.
- For nearby calls attributed to opposite wearers, the difference between
  arrival offsets had the expected sign in 10/11 comparisons on 119,
  3/3 on 078 and 3/3 on 090. The reversal at 3451/3545 versus 3537/3443
  was −2.1 ms. The 090 margins were only 0.2–0.5 ms. Drift, uncertain
  click marks, tag placement and indirect paths could matter. These
  comparisons share calls and cannot validate the assignments.

A separate calculation using decimal times, direct five-sample medians
and consecutive run lengths recovered the same 97 row pairs, six
forecasts, 28 windows and four groups. This checks arithmetic on the
same records. The next test needs new pairs recorded **before** either
whale turns, independent source checks from the audio, synchronized
movement and enough fast and slow examples on the same dates.

## What did the two-tag requirement leave out?

Could a missing annotation on the second tag hide all the useful
examples? In this [exploratory check](../../experiments/paired-coverage-plan.md),
start from **every wearer-labelled opening** on the six anchored
instruments in S01. Of 385, we kept 97. Another 107 had conflicting
credits or competing clicks, 34 had an onset within half a second
of the projected time but no matching opening, and 147 had no such
onset. Counting in both directions can count one sound twice.

Give every one of the 385 a chance on the other tag. Ignore the
second annotation, source disputes, spacing between forecasts and
matching to controls. Shift by the modal whole-second offset and
let clicks one and five each move up to one more second independently,
in order. Even choose the timing after seeing both traces. Keep the
original S06 coverage, shallow depth, motion and follow-up checks.

| Date and tags | Wearer openings | Covered | Could qualify, fast / slow | Possible positive |
|---|---:|---:|---:|---:|
| 29 Apr 2014 · 119a/b | 111 | 111 | 0 / 5 | 0 |
| 19 Mar 2015 · 078a/c | 93 | 74 | 7 / 39 | 0 |
| 31 Mar 2015 · 090a/b | 181 | 132 | 0 / 34 | 0 |

Even at ±2 s the 85 possible openings rise only to 91, still with
zero qualifying runs. All seven potentially eligible fast openings
are on March 19. **Recovering marks only on the second tag cannot
meet the original comparison minimum under these assumptions.**
We cannot bound missing series on the source tag, the 68 uncovered
openings, unanchored pairs or larger clock errors.

We then [searched the movement traces first](../../experiments/paired-time-plan.md).
Between the first and last matched starts, slide a hypothetical 0.4 s
opening through every sensor tick. The original checks could have
captured one run each on 119a and 119b, six on 090a, four on 090b
and none on 078a/c. The 0.8 s check gives the same counts. These
are per-instrument opportunities and can include a shared dive.
Across both scans the closest annotated start of **any** role or
length on either tag was still 41.0 s away on these nominal clocks.
An independent search backward from sustained runs confirmed the
counts and distances.

For example, check 119b at **2,507.1–2,530.9 s** and 119a at
**4,377.1–4,400.9 s** for the same interval. A 0.4 s opening there
could precede the run beginning at 2,537.5 s on 119b. Continuous
audio and independent annotation could distinguish missing calls
from quiet water. The timing gap alone cannot.

[Replay and inputs](../../experiments/README.md#paired-descent) · [Log](../../LOG.md#contributions) · [PR #14](https://github.com/DenisSergeevitch/whales2human/pull/14)
