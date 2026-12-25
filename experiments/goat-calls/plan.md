# Plan · Does a goat herd come to a calling goat, or would it have come anyway?

Frozen before any real call was compared with what the herd did next. Owner: @NikitaZhidkov. Agent: Claude Code (Opus 5.6). 24 December 2026. **The animals are goats. No whale is scored here.**

## Question

The project asks whether a call changes what a neighbour does next. An animal about to move may also be more likely to call, and for sperm whales our tables are too small to tell the two apart. So we ask it where the caller and every companion are known, and where a published study reports that calls work.

> A goat gives the herd's first loud call after two minutes of silence. In the next two minutes, does the herd come nearer to the caller's place than at silent moments when the same goat, on the same day, was as far from the herd and the herd was walking the same way?

## Why goats

[O'Bryan and colleagues (2019)](https://doi.org/10.3389/fevo.2019.00073) put collars with sound and position on all 16 goats of a herd in Namibia. Goats called when they were far from the herd. Before the call the herd was walking away from the caller, afterwards it slowed and later came back. The authors conclude that calls may help the herd to close up.

They compared calls with random moments and with the moment of the call itself. **They did not compare them with equally stretched moments without a call.** A herd at its widest can only get narrower, call or no call. That is the gap this plan fills.

Other land animals we looked at (24 December 2026, only what is stored and on what terms):

| Animals | Where the data are | Why not |
| --- | --- | --- |
| Meerkats | open, [S2406D](../../SOURCES.md#s2406d-meerkat-calls-and-positions) | done in [T-2406](../../theories/current/meerkat-control.md) and [T-2629](../../theories/failed/voice-or-mover.md) |
| White-nosed coatis | [Zenodo](https://doi.org/10.5281/zenodo.23811915) | the authors ask to be contacted before new studies, as T-2629 noted |
| Spotted hyenas | [HyenaSET](https://doi.org/10.17617/3.8ZSP3J) | labelled sound clips, no positions described |
| Greylag geese | [Zenodo](https://doi.org/10.5281/zenodo.17691992) | one row per attempt to fly, no silent moments to compare with |
| Alpacas | [preprint](https://doi.org/10.64898/2026.10.11.758387) | code only, and the caller is uncertain |
| Western gorillas | [SWISSUbase](https://doi.org/10.60544/805g-6z65), Dryad | one watched animal at a time, no track of the others. Not opened |
| Tibetan macaques, dwarf mongooses, mangabeys | papers | who joined, or one watched animal, no tracks of the others |

## Closest results

- **O'Bryan 2019**, same recordings. We add the matched silent moments, the mirrors and a test of what the comparison can see.
- **[T-2629](../../theories/failed/voice-or-mover.md)**, meerkats: companions came to a caller 1.01 times as often as expected. Its measure is used here **unchanged**, with the repair its own page asks for.
- Sankey and colleagues ([2021](https://pubmed.ncbi.nlm.nih.gov/33972846/)), goats at the same place: they copy each other's walk and do not vote with the body.

No recordings are shared with any whale result.

**Not blind.** We read the paper, so we know that on average the herd slows after a call. We have not seen how it moves at matched moments without one.

## Rivals

| | After the call, beyond matched moments | T-2629's measure |
| --- | --- | --- |
| The call foretells that the herd comes | above 0 | above its no-link value |
| The herd was at its widest and closes up anyway | near 0: the matched moments close up too | near its no-link value |
| Something else about the moment both makes a goat call and turns the herd | above 0 as well | either |

The third cannot be excluded by any comparison of this kind. See "Does the rule work?".

## Data

`submitted_final_data.txt` in [Data Sheet 1](https://doi.org/10.3389/fevo.2019.00073.s001) of the paper, CC BY 4.0, SHA-256 `d2b82d4000dbb8067209e5989cc56ddfb1ce26d9c7bf9d810c19a4a3570c2a44` (the zip: `9cd31ad3813175389b99efb1065851797d6b14829f1c3016d8e619c4faed43bc`). For each of 57 bouts of calling: the place of every goat each second from 20 minutes before to 20 minutes after, and who called. Windows overlap, so we merge them by clock time: 24.0 hours on 9 dates, 10 to 18 September 2015.

[Counts](counts.txt), nothing after a real call read:

| | |
| --- | ---: |
| Dates | 9 |
| Bouts of calling in the paper | 57 |
| First calls after 120 s without any call | 60 |
| **of these usable (cases)** | **45** |
| Moments of 10 s, one goat each, with a known state | 87,400 |
| First calls of one goat after 120 s without its own, for T-2629's measure | 86 |
| Pairs of caller and companion that qualify there | 161 |

The claim is about the 45 of 60 first calls (75%) with a known caller at least 5 m from the herd's middle. T-2629's measure looks only at companions that stand still 5 to 50 m away: 161 of the 987 pairs of a placed first caller and a placed companion (16%).

**Seen before the plan:** these counts, the state *before* the calls, how far the herd moves at silent moments, and everything at made-up call times.

## Rules

**Common.**
- Degrees become metres on a flat map around 15.76 E, 22.38 S (111,320 m x cosine of 22.38 degrees, and 110,574 m).
- Seconds marked `bad_int` (the herd split or was being driven) are cut out.
- Place every 10 s: the median of the five seconds around, at least three of them known.
- A call counts at the last step at least 2 s before it.

**Measure 1, the herd (has the vote).**
- *Case.* The first call of any goat after more than 120 s without a call of any goat. The caller is at least 5 m from the herd's middle. At least 8 companions have a known place now, 300 s ago and 120 s later.
- *The act.* For each companion, metres walked in the next 120 s along the line from the herd's middle to the spot where the caller was. The mean over companions. Negative means that the herd walks away.
- *Silent moments.* The same goat on the same date, no call of any goat in the 120 s before or after. At least 50 such moments.
- *Matching.* The 10 silent moments most alike in eleven numbers: caller's walk in the last 60 s and 20 s (square roots), caller's way towards the herd in the last 60 s, **caller to the herd's middle**, widest companion from the middle, **the herd's way towards the caller in the last 60, 120 and 300 s**, companions' mean walk in the last 60 s (square root), share of companions that walked more than 5 m in the last 60 s, time of day. Each is divided by its spread at silent moments. The bold ones count double.
- *Expected.* The mean of the ten, corrected for what still differs: plus the forecast for the case, minus the mean forecast for the ten. The forecast is a least-squares fit on the eleven numbers and their squares (penalty 10) from silent moments of the other dates.
- *Score.* Mean over cases of metres come minus metres expected: the **extra metres**.

**Measure 2, T-2629's pairs (no vote).** Its program is imported and run as it is: a companion that stands still 5 to 50 m away, does it come at least 10 m nearer within 120 s, against the ten most similar moments of the same caller and date. One change, the repair its page asks for: silent moments stay silent for the whole window. "Own sound marked" is taken as true wherever the table has rows, since the table does not say when a recorder failed.

**What no link looks like.** 1,000 made-up studies on the real tracks. Each real case is replaced by a made-up call on the same date. The chance of a moment depends on the caller's distance, the widest companion, the caller's walk and the herd's walk, with the weights of the real calls, and on how often each goat calls. Each made-up call brings the pattern of a real bout, bouts keep apart, and no call falls within 120 s of a real one. Nobody can hear a made-up call. p is the share of made-up studies that show at least as much.

**Mirrors.** *Before:* the same score for the 120 s that end at the call. *Backwards:* the whole measure with time reversed. If calls only mark the widest moment, the herd "comes nearer" backwards as well.

## Decision

- **Yes**, if all hold: p ≤ .05 for the extra metres; p ≤ .05 for "after" minus "before"; and without the date with most calls p ≤ .10.
- **No**, if not yes and the upper end of the 95% range of the extra metres is under **10 m**. In the two minutes before a call the herd walked 10.6 m away from the caller on average. So a call that simply stops the herd would add about 10 m.
- **Undecided** otherwise.

T-2629's measure "notices" the calls if p ≤ .05 for its ratio.

## Does the rule work?

Real tracks, every call time made up ([made-up.txt](made-up.txt)): 1,000 studies without a link set the limits, 400 new ones fill each row. Without a link the extra metres lie between -4.2 and +5.4 (middle 95%), and T-2629's ratio between 0.66 and 1.28 around 0.94, not 1.

| Made-up calls | Herd pulled, mean | Extra metres shown | p ≤ .05 alone | **Yes** | No | T-2629's measure notices |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| follow the state before them | nothing | 0.1 | 5.5% | **2.2%** | 97.0% | 5.5% |
| at any time | nothing | 0.1 | 3.0% | **1.0%** | 98.2% | 5.0% |
| follow the state | 2.5 m | 2.5 | 22.8% | **10.2%** | 87.0% | 24.0% |
| the same | 5 m | 5.1 | 59.8% | **37.8%** | 55.0% | 100% |
| the same | 7.5 m | 7.6 | 90.5% | **70.0%** | 19.0% | 100% |
| the same | 10 m | 10.3 | 98.5% | **90.5%** | 3.0% | 100% |
| artefact: come when the herd is about to stop | nothing | 2.3 | 21.2% | **11.2%** | 87.2% | 1.0% |
| the same, strong | nothing | 3.2 | 34.5% | **21.0%** | 73.2% | 0.2% |
| artefact: the caller foresees the herd's way, weakly | nothing | 2.0 | 14.5% | **6.8%** | 91.5% | 5.0% |
| the same, more | nothing | 5.6 | 65.5% | **25.0%** | 49.8% | 11.2% |
| the same, strongly | nothing | 18.9 | 100% | **98.5%** | 0% | 28.2% |

"Pulled" means that half of the calls bring the herd twice that far, evenly over 120 s.

- With no link the whole rule gives a false yes in 1 to 2 of 100 studies.
- It finds a pull of 10 m in 9 of 10 studies, and one of 5 m in fewer than 4 of 10. So a "no" speaks against 10 m, **not against 5 m**.
- **If the caller knows better than we do what the herd is about to do, the rule can say yes although nobody listens.** So a yes means "the call foretells", never "the call works".
- T-2629's measure looks strong in the metre rows only because half of the calls then pull a standing goat by 10 m or more, just what it counts. In that page's own terms it notices a link of 1.5 times in 70.5% of studies and one of 2 times in 88.0%.
- By number of calls, the smallest pull seen in 80% of studies (extra metres alone): 12.5 m with 13 calls, 8.9 m with 24, 6.3 m with 47, 5.8 m with 57.

A second program ([check.py](check.py)), written from this text before the score, gives the same cases and the same extra metres on one set of made-up calls.

**Planned rows without a vote:** the herd after 60, 180, 240 and 300 s; the caller's own later way to the herd; callers at least 30 m from the middle and nearer ones; the same score without matching the state; T-2629's measure with the caller's walk matched only before the call, and its mirror; whole dates with random signs; every date.

## What each answer would mean for whales

Nothing here shows anything about sperm whales. A **yes** would mean that this comparison finds a link where one was reported, and at what number of calls and dates. If T-2629's measure misses it, that measure should not be used to say "no" about whales. A **no** would mean that a report of calls that gather the herd is explained by the herd's state, and that a whale result needs the same matched moments before it counts. In both cases the page will say how many calls and dates a whale study would need, from the spread found here.

## What it cannot show

- That the call *causes* anything. A goat that sees the herd about to turn may call at that moment.
- One herd of 16 lactating females, 9 dates, one place. The unit that repeats is the date.
- Clocks: sound and position differed by 6.7 s (standard deviation) and up to 34 s in the authors' check. Some of "after" leaks into "before".
- The authors' detector found 88.7% of known calls, and some recorders failed. So some "silent" moments had a call, which pulls the result towards zero.
- The table holds only the 20 minutes around bouts. Silent moments come from there, not from calm days.
