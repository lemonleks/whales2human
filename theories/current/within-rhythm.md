# Does the next voice follow the small variations in a Caribbean rhythm?

[T-338](https://github.com/DenisSergeevitch/whales2human/pull/338) ·
@Waland2 with OpenAI Codex · [plan and decisions](../../experiments/within-rhythm-plan.md)
· [replay](../../experiments/README.md#within-a-caribbean-rhythm)

**Inconclusive, exploratory.** Both voices already used the same rhythm. On the next
call, borrowing the other voice's timing beat repeating the recipient's
last timing in **46 of 138** early cases and **6 of 24** later ones.
Borrowing did better on average by avoiding a few large errors. In
each sample, omitting just one reply reversed that advantage.

## What counts as the local rhythm?

Take five clicks with two long gaps followed by two short ones. Each
long gap must exceed both short ones and the first pair must take at
least 1.4 times as long as the last pair. This is the broad timing
rule in [#204](https://github.com/DenisSergeevitch/whales2human/pull/204).
It can also occur at the start of longer calls.

Among exactly five-click codas the pattern occurred in **1,756/3,390**
in historical Dominica ([Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues),
2005–12) and **73/7,005** in the Pacific
([Hersh et al., S02](../../SOURCES.md#s02-pacific-codas), v2).
Averaging proportions equally over dates containing fives gives 54.18%
on 79 dates versus 2.08% on 218. The seven named Pacific clans range
from 0 to 7.48% by that measure. When this rhythm did occur, its
average shape was similar across oceans. Click three fell 63.25% of
the way through in Dominica and 66.53% in the Pacific, weighting dates
with matches equally. The regions differ in sampling, years and
annotation. The Pacific file supplies a repertoire comparison only.

[Gero, Whitehead and Rendell](../../SOURCES.md#s82r-recording-identifiers)
describe a stereotyped Caribbean 1+1+3 coda. Of the 1,756 historic
matches here, only 1,415 carry that label, 289 are 5R1 and 52 are
5-NOISE. This proxy cannot identify a clan. We ask about variation
*inside* the pattern because so many apparent matches in #204 and
[#272](https://github.com/DenisSergeevitch/whales2human/pull/272)
were already predictable from the second voice.
The [switch test](split-switch.md) asked if B would change from
an even opening. Here B has already used the local form.

## The forecast

At the first click of the presumed tag wearer **B**, put click one at
0% and predict where clicks two, three and four will fall on the way
to click five at 100%. Only scoring uses B's eventual span. For example,
if click three lands 600 ms into an 800 ms opening, its position is 75%.
This tests how B continues after starting. [W03](../../discoveries/paired-starts.md)
asks how early a second voice can start. The [pace forecast](../failed/recipient-pace.md)
tested the total time to click five. Here the same rhythm stretched
to twice its duration would have exactly the same score.

- **Repeat** the positions in B's last coda P.
- **Local** averages P with the usual Dominica positions, 31.96%,
  63.25% and 82.67%. Compute these on the 71 historical dates with
  a match, averaging within date first.
- **Copy** averages P with the positions in the latest other voice A.
  Both forecasts that average two shapes already know that A and P
  share the pattern.

A pools the local nonwearer labels. P and B have the local wearer
label (1). These are inferred roles. A need not be the same animal
from one forecast to the next. A's fifth click has already reached
the tag. We do not know when B decided to start or changed its plan.

The [pre-score plan](https://github.com/Waland2/whales2human/commit/7bc3bf5c16d1c837008b5e4073381d71854c34cd)
compares Local with Copy. Average squared errors over the three positions,
then calls within a date, then dates equally. Lower is better. Wins count
individual calls, including those on the busiest dates.

| Date | Cases | Repeat | Local | Copy | Copy beats Repeat | Copy beats Local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014 Apr 16 | 0 | — | — | — | — | — |
| Apr 24 | 10 | 0.594 | 4.389 | 1.110 | 0 | 10 |
| Apr 29 | 1 | 0.730 | 2.491 | 3.764 | 0 | 0 |
| 2015 Mar 2 | 64 | 22.112 | 21.404 | 15.574 | 28 | 43 |
| Mar 19 | 16 | 9.357 | 10.454 | 6.359 | 10 | 13 |
| Mar 26 | 43 | 1.777 | 5.506 | 4.444 | 7 | 20 |
| Mar 31 | 4 | 1.373 | 1.450 | 2.099 | 1 | 1 |
| **Development** | **138** | **5.991** | **7.616** | **5.558** | **46** | **87** |
| 2016 Apr 12 | 0 | — | — | — | — | — |
| 2018 May 20 | 23 | 9.738 | 11.980 | 8.647 | 6 | 11 |
| May 23 | 1 | 2.461 | 13.556 | 2.751 | 0 | 1 |
| **Later** | **24** | **6.100** | **12.768** | **5.699** | **6** | **12** |

Copy saved **2.057 and 7.069** squared percentage points against Local,
above the planned 0.25. Deleting each date saved 1.303–2.723 and
3.333–10.805. Using the historical positions alone cost 17.071 and
32.815. Even optimizing the mixture of Local and Copy in hindsight
could save at most 2.725 and 7.069 over Local.

**Did the most recent example matter?** Rotate whole A shapes
within each recording, keeping B's history and the target order fixed.
Only 19/24 and 5/6 recordings allow shifts. **1,275/10,000** alignments
tied or beat Copy in development (observed plus 9,999 random, seed 763)
and **8/900** later (all combinations). The later result favors the
actual pairing. One date supplies all movable later cases. The rule
required at most 5% in **both** samples. This failed in development,
while the planned outright rejection required a nonpositive saving.
Rotations can disturb trends in speed. These are sensitivity checks
on reused dates.

## The two replies that tip the balance

- **S01 rows 391 / 397 / 398**, March 2. Five other series started
  between P and A. B began 764 ms after A's fifth mark. Instead of
  continuing the pattern, B made a 16-click series, the sole change
  in 138 targets. Click three fell at 48.71%. Repeat predicted 76.15%,
  Copy 67.57%. Both missed badly. Across the three positions Copy cut
  the error from 427.61 to 219.72. Omit this one case and Repeat
  beats Copy **4.918 to 5.018**. On the same recording, 342 / 343 / 344
  illustrates the opposite danger. Copy cost 131.21 versus Local 50.42.
- **May 20, sw140b_Coda_25 rows 63 / 64 / 65**. B started 1.112 s
  after A's fifth mark. Click three moved from 59.38% to 72.13%,
  past A's 66.97%. Copy cut the error from 59.78 to 32.18. Omit that
  case and its later saving over Repeat changes from +0.401 to −0.202.
  The two-click audio check below could not distinguish the sources here.

Both cases remain in the scores. Omitting March 2 flips Copy's gain over
Repeat to −0.789. Keeping May 23 alone gives −0.290. Using mean absolute
error also favors Repeat, 1.266 vs 1.583 points early and 1.550 vs 1.853
later. These are post hoc checks of sensitivity to large misses.

## Could shared pace explain the gain?

| Check | Development | Later |
| --- | --- | --- |
| P finished before A began, Local → Copy | 47 cases, 12.508 → 7.923 | 8, 15.897 → 7.899 |
| Disjoint triples in time order, Local → Copy | 97, 8.834 → 5.668 | 19, 12.989 → 5.368 |
| Both previous openings regular by W03, Local → Copy | 5 on one date, 3.386 → 1.957 | None |
| Replace Local's template with labelled historic 1+1+3 only | 6.272 | 10.630 |
| Use the 25 historic matches closest in **A** span | 4.941 | 8.228 |
| Use the 25 closest in **P** span | 4.707 | 6.618 |

The last three checks followed the early scores. Matching P's span
beat matching A's on three of six early dates and both later ones.
Dropping March 2 changed the early mean saving from +0.234 to −0.122.
Copy still beat both speed controls later. On 95 early triples with
both P and A verified against 1+1+3 catalogue labels, **Repeat 2.755**
beat Copy 4.315 and Local 6.863. On 103 with an earlier accepted A
in the same recording within 60 s, Copy did better than substituting
that earlier example, 5.619 vs 6.296. The earlier source may differ.

*Note of 25 December 2026 from [T-2793](../../experiments/one-day-two-names/README.md), [#2793](https://github.com/DenisSergeevitch/whales2human/pull/2793).* The program finds March 2015 by the ending
`03/2015` and misses 762 rows written `03-2015`. With all dates read, 117 early triples have both labels:
Repeat 3.166, Copy 3.581, Local 6.116. The order and the verdict stay. The numbers above are left to the owner.

On all 138 early cases add recent activity, both spans, lags, P's
positions and the wearer's depth, pitch and their two-second changes
before A ([Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)).
Fit errors on other dates only. Applying Local's correction to both
gave 7.929 vs 16.837. This could overcorrect Copy. Training each
correction separately still gave 7.929 vs 9.113. Both fits performed
worse than the simple forecasts. The evidence cannot establish why
these whales changed their timing.

## What was observable?

Use [one tag per development date](../../experiments/README.md#which-recordings-count)
and the T-37 release buffers. No spent dates. Use [Assayag et al.,
S19A](../../SOURCES.md#s19a-retagged-deployment) for sw103a and to check
S01 focal credits on the same deployment, onset and four gaps within
1 ms per quantity. Use [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)
for May. Of 30 worksheets, exclude three alternate views (89 calls),
eight with incomplete roles and disputed b27 (327 more). Check credits
on all views. Disputed sw143a sheet 8 supplied no triple.

| First exclusion at each B onset | Early | Later |
| --- | ---: | ---: |
| Recordings / series / marks screened | 101 / 2,453 / 13,891 | 32 / 565 / 3,061 |
| B starts | 860 | 295 |
| No finished recent P | 104 | 49 |
| No recent A | 210 | 95 |
| A fifth unavailable or outside time rule | 304 | 94 |
| Other histories including regular controls | 63 | 32 |
| Missing or invalid target opening | 1 | 0 |
| Credit check failed | 9 | 0 |
| Competing mark | 31 | 1 |
| **Scored** | **138** | **24** |
| Distinct series / marks in scored triples | 356 / 1,859 | 67 / 397 |

Take the most recent starts on the same recording (P within 16 s,
A within 8 s). A5 must arrive after P starts and ≥100 ms before B.
Require five marks within 2 s with gaps ≥15 ms. Check the first five
for competing marks within 2 ms and near-copies of A. Block wearer
credits with equal length and all gaps within 2 ms on another tag.
No additional release or near-copy losses. Role and coverage checks
are retrospective. Unmarked intervals cannot establish silence.
Each date stays together. These annotations have been studied before.
The 162 overlapping triples cannot be counted as independent encounters.

### Can we separate the voices?

S19A pulse spacing supports 89 early triples under the
[median check](../../experiments/within-rhythm-plan.md#t-338-implementation-decisions-before-scoring).
Local cost 8.108, Copy 5.925, Repeat 6.565. Assignments and echoes
remain uncertain.

**April 29, 2014.** For 31 early triples another tag had annotations
that day. Just one had any match within 2 ms per gap. All three
openings matched uniquely, S01 3513/3514/3515 on b to 3418/3419/3420
on a. The roles reversed as expected. The a-minus-b onset offsets were
1870.1609, 1870.1597 and 1870.1604 s. The largest gap disagreement in
the first five clicks was 0.0666 ms. No wearer credits conflicted.

Click three landed at **66.40%**, close to Repeat's 65.88%. A's was
72.89%, pulling Copy to 69.39%. Only P and B matched at full length.
A's disputed [extra gap](https://github.com/DenisSergeevitch/whales2human/pull/98)
of 6.95 s on b falls after click five. S19A rows 3513 and 3608 give
five clicks on both tags but median within-click pulse spacings of
3.33 and 7.07 ms for A. Matching annotations cannot establish a direct
path. Omitting this date still saves 2.723 vs Local.

**May 2018.** Use the [T-108 waveform check](../../experiments/early_entry.py)
on the first two marks in each series. Require within-series similarity
≥.65 and similarity of A to either other series <.55. One weak, 22
uncertain, **one pass**. A different orientation can also change the pulse.

In that pass, **sw140a_Coda_15 rows 16 / 17 / 18**, P started 101 ms
after A started. P and B had pulse similarities .905–.964. A compared
with either reached .542. Repeat cost **7.001**, Local 8.628, Copy 9.160.
Only B matches a full series on the other tag, b19 row 14, marked
nonfocal there. The [T-202](../failed/sensor-shape.md) alternate views
changed no scores. A and b19 row 13 differ by over 4 ms in gap four.

A retrospective check used eight other matching series to align these
files by 1.19037 s. Peaks cleared the strength check within ±10 ms of
15/15 expected times on b19 versus 9/30 at ±50 ms offsets. P has no
matching series there. Its last search window includes a mark from
row 13. Energy alone cannot assign a path, verify hearing or identify
the caller.

**Independent calculation.** A separate decimal-time reconstruction working
backward from B reproduced every triple, all position forecasts to
six decimals, both rotation counts by dot products and the pivotal
deletions. Augmented least squares and a direct lag search reproduced
the motion scores and audio decisions. This checks the calculations on
the same observations. The later dates are now used.

**Open question.** On new paired tags from two vocal clans, mark sources
independently and verify arrivals before the recipient starts. Freeze
the local reference for each clan on separate dates. Compare Copy to
Repeat and the blend using the 25 nearest P spans. Keep the same
0.25 saving and 5% rotation limits against both in each clan, with
positive gains after dropping each date. Include cases where forecasts
disagree and retain every unexpected change.

## Same-event annotation-boundary audit

The [T-338 S01/S19A reanalysis](../../experiments/within-rhythm-boundary-s25/checks.md)
originally matched 64 triads with identical recording labels. A 24 December
correction found 13 fused S01 openings after restoring full S19A marks.
None entered a scored triad. The unique onset-and-interval credit screen
excludes these changed boundaries by design. Pairing the original cohorts
by tag, role, onset and intervals recovered 96 of 97 S01 trials. Copy lost
to Repeat (5.739922 vs 5.620372). With full marks the native cohorts had
97 and 98 trials, and 97 pairs yielded 5.667738 vs 5.684847. The sign
changes with the eligibility of one 31 March trial. The effect of changed
boundaries remains unresolved, and the T-338 result remains exploratory.
