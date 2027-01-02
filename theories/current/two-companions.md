# T-1931 · Two companions: they move together, and one of 14 tests hints that one goes before the other

**Tagged sperm whales within a few kilometres of each other change course and speed in the same hour.** One group of four also hunted at a like depth in the same dive. That much held in planned tests.
**In 14 tests of whether one whale goes before the other, or whether a sound does, one passed and stands.** In one pair of the Gulf of Mexico the companion's last hour helped to forecast a whale's next hour (weight +0.19, p = .002, .034 after counting all tests). It removed 0.8% of the error. It may be an artefact: the companion may only mend GPS errors, which is possible and not proven. A second test passed its limit (p = .012), but a check undid it. The other 12 did not pass as first scored. With corrected records one of them, nine sounds before a turn, passes its limit (p = .014) but neither of the two checks its plan asks for ([below](#with-corrected-records)).
**What this does not say:** that they do not listen. Most of these tests would miss a weak reaction, and whales that react within minutes look the same as whales that follow one shoal of prey.

**Later check** · @Billibonk with OpenAI Codex · [#5508](https://github.com/DenisSergeevitch/whales2human/pull/5508). [Locking the July forecast](position-error.md) gave a 1.74% gain across five August dates. This reuses the pair behind the one-hour result. Its GPS error budget depends strongly on one other animal.

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Questions, plans and scores by Claude (Opus 5.6) through Claude Code · 22 and 23 December 2026 · [all scores as a table](../../experiments/two-companions/tests.csv) · [replay](../../experiments/README.md#two-companions)

**You can read this page instead of 19.** Each test has its own plan, pushed before its score, and its own page with checks and limits. Plan, programs, checksums, output and page of each are in this repository, and the commits of the plans are in its history. The first test was reviewed in [#1929](https://github.com/DenisSergeevitch/whales2human/pull/1929), the others came with [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931).

## The tests

*p* is one-sided unless its plan says otherwise. The limit was fixed in the plan. "Would have found" is how often a planted effect of that size passed.

### Do they do it together?

| Question | Cases | *p* (limit) | What the test would have found | Answer |
| --- | --- | ---: | --- | --- |
| [Do whales within 5 km change course and speed in the same hour?](shared-turn.md) [#1929](https://github.com/DenisSergeevitch/whales2human/pull/1929) [plan](../../experiments/shared-turn/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/70f940492fb606434ca02d81d08367f15ecc474e)) | 187 pair-hours, 14 pairs, Gulf of California | .0001 (.05) | a shared part of 20%: 68%, of 30%: 99% | Yes |
| [The same in the Gulf of Mexico?](shared-turn-again.md) [plan](../../experiments/shared-turn-again/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/a92855bcee5367ed7913dc961a80eeb2469a1938)) | 280 hours of one pair | .0001 (.05) | as much as in the first sea: 100% | No verdict: the plan asked for three pairs, whatever the score |
| [Do companions change course in the same ten minutes?](course-minutes.md) [plan](../../experiments/course-minutes/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/4d7fdf0e700706c054487602cd2388ea2f4a8c16)) | 658 moments, 8 pairs, Dominica | .005 (.01) | a shared part of 10%: 94% at a limit of .05 | Yes, loosely and unevenly: without one pair .18, without two broken compasses .0001 (both seen after the score) |
| [Do companions at depth climb and drop in the same two minutes?](../failed/depth-minutes.md) [plan](../../experiments/depth-minutes/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/9089cdd1b405f551038e959b52ceb60f4e2354bb)) | 877 minutes, 103 meetings | .87 (.025) | correlation of .1: 90% | Not shown |
| [Do companions leave the surface within two minutes of each other?](../failed/two-minutes.md) [plan](../../experiments/two-minutes/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/c3e5926c7282fd18bf1595a99e4eac3c2399a723)) | 17 departures of one whale, Norway | .24 (.05) | joining in 20% of cases: 27% | Too small to tell |
| [Do companions begin their long shallow rests within two minutes of each other (lead of T-1621)?](rest-together.md) [plan](../../experiments/rest-together/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/facb7d3e1416b30f6bb182eff82cfb88f733253e)) | 84 rests, 3 whales, Gulf of California | .0018 (.05) | a quarter of the rests: 84% | Yes, but 20 of the 24 cases are one series of four hours. With the start of the series kept .06 |

### Does one go before the other?

| Question | Cases | *p* (limit) | What the test would have found | Answer |
| --- | --- | ---: | --- | --- |
| [Does the companion's last hour foretell a whale's next hour?](../failed/companion-course.md) [plan](../../experiments/companion-course/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/4e5bd3f1742194faa5aeafcb5a98d0c11eae8845)) | 948 moments, 22 whales | .90 (.05) | weight of .2: 85%, of .1: 32% | Not shown |
| [The same in the pair of the Gulf of Mexico?](one-ahead.md) [plan](../../experiments/one-ahead/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/0d881b485c2ee2ed309bad2c4968a194ebc18ff2)) | 945 forecasts, one pair | .002 (.05) | weight of .2: 93%, of .1: 44% | **Passed.** A link of 0.8% of the error in one pair, possibly by mending GPS errors |
| [Is one whale of a pair always the first to change course?](../failed/who-turns-first.md) [plan](../../experiments/who-turns-first/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/15dbf17599bc01b1df63ae831af1cdab1898e4b0)) | seven pairs | .059 (.05) | 15 min behind: 82 to 96%, 10 min: 36 to 53% | Not shown |
| [Does a whale head for its companion?](../failed/towards-companion.md) [plan](../../experiments/towards-companion/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/19dc8928efce0f10b191464e715fba011e4d9c74)) | 762 moments, 19 whales | .93 (.01) | 200 m an hour for each km: about 90%, 100 m: about 30% | Not shown |
| [The same in the pair of the Gulf of Mexico?](../failed/pull-together.md) [plan](../../experiments/pull-together/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/71f59af07819a08a717ded0d848bf26a2352c62c)) | 582 forecasts | .13 (.01) | a fifth of the distance in an hour: 98%, a tenth: 33% | Not shown |
| [Does the next dive go to the depth where the companion has just hunted?](../failed/catch-up.md) [plan](../../experiments/catch-up/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/80acecaa7aed794bc96a04f3da7e2b822952a9be)) | 423 dives, 8 whales | .48 (.05) | a fifth of the way: 100%, a tenth: 70% | Not shown |
| [Does a whale go to the depth where its companion is hunting now?](first-down.md) [plan](../../experiments/first-down/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/40a93f4ef881780f881dd742f765ab571d72728c)) | 247 dives, 8 whales | .012 (.05) | 20% of the way: 96%, 10%: 38% | Undone: a shared drift of depth passes in 20 to 70% of tries |
| [The same on other whales?](../failed/first-down-again.md) [plan](../../experiments/first-down-again/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/c01c20091126c1808ea8b47172ecbd8eb5a72e39)) | 67 hunts, 10 dates | .059 (.05) | the size seen before: 19% | Not repeated, too small to tell |
| [Does one whale's climb or drop come back in the other two minutes later?](../failed/depth-minutes.md) [plan](../../experiments/depth-minutes/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/9089cdd1b405f551038e959b52ceb60f4e2354bb)) | 1,737 minutes | .80 (.025) | one whale copies a fifth of the other's moves: 60%, a tenth: 17% | Not shown, a weak no |
| [Does a whale come up faster when its companion is ahead?](../failed/rise-faster.md) [plan](../../experiments/rise-faster/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/79f631ae1fc9f088cb64ed8a7b75d9abae017885)) | 423 ascents, 8 whales | .11 (.05) | 10% faster: 78%, 5%: 32% | Not shown |

### Does sound or meeting matter?

| Question | Cases | *p* (limit) | What the test would have found | Answer |
| --- | --- | ---: | --- | --- |
| [Do they change course together more after joint time at the surface?](../failed/meet-to-turn.md) [plan](../../experiments/meet-to-turn/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/fa2ffdb96c2beab82b0d29fa0e3b67cc8b01675c)) | 144 pair-hours, 12 pairs | .33 (.05) | a difference of .26: 43%, of .64: 85% | Not shown, open |
| [Do they change course together more after codas?](../failed/coda-turn.md) [plan](../../experiments/coda-turn/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/f536c24442029ffd0f461d347184e1c1bdc57f49)) | 444 moments, 104 after codas | .89 (.02) | common turn of 90 degrees: 85%, of 60: 58%, of 30: 3% | Not shown |
| [Does any of nine sounds of a companion go before a turn?](../failed/course-map.md) [plan](../../experiments/course-map/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/535b97401e6cc2f6a6e2c256d44638cb5d39bf83)) | 27 cells, ten listeners, five dates | .045 (.03) | turn of 60 degrees after each coda: about 50%, of 30: none of ten | Not shown |
| [Does a whale leave the surface sooner after its companion's feeding buzzes (lead of T-1655)?](../failed/buzz-goes-down.md) [plan](../../experiments/buzz-goes-down/plan.md) ([commit](https://github.com/DenisSergeevitch/whales2human/commit/35f180069a1bd69ab0535aaef19638b4dae097e3)) | 58 departures, 7 whales, 3 dates | .32 (.05) | odds x1.74: 50 to 74%, x1.4: 28 to 46% | Not repeated, a weak no |

## Counting all of them

Twenty planned scores, six under the *p* of their own plan, where luck alone gives less than one. One of the six gets no verdict by its plan, because it is a single pair. Corrected for their number (Holm), four stay at or below .05: the shared changes in the Gulf of California and in that pair, the common rests (.032), and the small link in the same pair (.034). The common rests are in effect one event, and a stricter chance leaves p = .06. The looser link off Dominica does not (.08). [holm.py](../../experiments/two-companions/holm.py)

The scores are not independent. Eleven use the same whales of the Gulf of California, three the one pair of the Gulf of Mexico, and three share dates off Dominica (six, five and four of them).

## With corrected records

*Added 2026-12-24.* Some depth records of S06 run on after the tag had come off the whale and floated up ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) by @boris-timofeenko), and some hold sensor faults ([#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927) by @sergey-nechaev). We ran the programs again with the records cut there and the faults mended, by [cut/sitecustomize.py](../../experiments/two-companions/cut/sitecustomize.py) ([output](../../experiments/two-companions/corrected-records.txt)). Four of the tests read these records.

| Test | As scored, p | Corrected, p | Verdict |
| --- | ---: | ---: | --- |
| [Common course within ten minutes](course-minutes.md) (limit .01) | .005 | **.0001** | Stays, clearer |
| [Nine sounds before a turn](../failed/course-map.md#with-corrected-records) (limit .03) | .045 | **.014** | Passes the limit, but not without one date (.54) nor in the second program (.14). **Not claimed, a lead** |
| [Common turns after codas](../failed/coda-turn.md) | .89 | .84 | Stays |
| [Rising faster with a companion ahead](../failed/rise-faster.md) | .11 | .11 | Stays, the planned score uses another source |

With the corrected p in the count below, the common course within ten minutes joins the four that stand, and the nine sounds do not (Holm .20): `holm.py --corrected`. The correction came after all scores were known.

*Added 28 December 2026 by @sergey-nechaev ([#4587](https://github.com/DenisSergeevitch/whales2human/pull/4587)):* seven of these tags also have a [posture that drifts during dives](../../discoveries/drifting-posture.md). With that put right on the corrected records the nine sounds miss their limit (p = .053) and are no lead any more. The common course within ten minutes stays at .0001 and the common turns after codas at .77. On the records as scored the common course goes from .005 to .017 and misses its limit. [Second round of the posture audit](../../experiments/posture-audit/second-round.md)

## Together with what was accepted before

| What | Holds | Does not hold |
| --- | --- | --- |
| **Course** | One course at depth ([shared course](../../discoveries/shared-course.md)), common changes within the hour, and one changing course within some tens of minutes ([course within minutes](course-minutes.md)). A small link to the companion's last hour in one pair, possibly an artefact ([one hour ahead](one-ahead.md)) | A steady leader (this page). Within two minutes: none at one recorder (shared course), a weak one off Dominica after the score (+.10, p = .002) |
| **Depth** | 19 m nearer in the same dive, one group ([T-1566](same-depth-again.md)) | A place with features of half a kilometre or wider as the whole reason ([same place](../failed/same-place.md)), a shared depth at 3 to 20 km ([#1603](https://github.com/DenisSergeevitch/whales2human/pull/1603)), following in the next dive (this page) |
| **Time of diving** | Hunting in the same minutes ([T-1351](hunt-together.md)) | Adjusting dive by dive ([T-1357](../failed/stay-in-step.md)), ending together ([T-1434](../failed/end-together.md)), waiting for each other ([T-1526](../failed/who-waits.md)) |
| **Leaving the surface** | Together within a minute off Dominica ([T-1546](after-tagging.md)) | The same in the Gulf of California ([T-1565](../failed/together-again.md)), where two minutes is a lead |
| **Rest** | Two pairs off Dominica to within seconds ([T-1621](asleep.md)), three whales off Mexico in one series (this page) | Rest by rest in step off Mexico: a lead |
| **Sound** | | Nine sounds before a change of depth ([T-1667](listener-map.md); it could mostly not test departures and turns), codas as a sign to leave ([T-1502](../failed/leaving-or-hearing.md)) |

## What this means for the question of the project

- **Look at the same moment, not at the next one.** What two companions do agrees within the hour and within the dive. A forecast from what the other did an hour or a dive ago helped once, by 0.8% in one pair, and was not shown to help in the other tests.
- **Moves alone cannot tell listening from a common shoal of prey.** All tests on this page that hold are open to that explanation, and more tests of this kind will not remove it.
- **What went wrong and may help others.** A comparison of a dive with neighbouring dives gives false alarms when the depth of both whales drifts slowly ([First down](first-down.md)). Two whales that begin their first hunts together stay in step by their cycles alone: with one record slid for chance, whales of different dates pass for partners in 30% of studies ([T-1930](https://github.com/DenisSergeevitch/whales2human/pull/1930)). The way to a companion also tells where the whale itself has been, so strangers passed at .05 in 18% of tries. With the whale's own last twelve hours in the forecast it was still 12 to 14%, which is why that test has a limit of .01. A made-up effect must be planted in the odds, and a whale can leave only once per rest: in one test we got this wrong, and a power of 100% became 50 to 74%.

## Where we stop

**We will not ask further questions of this kind on these recordings.** The six dates off Dominica, the pair of the Gulf of Mexico and the whales of the Gulf of California have each been asked many times.

**What would reopen it:** sound, depth and position on two tags at once, with clocks checked, and a moment when only one of the two can know something. Failing that, a playback.

## Limits

- One agent wrote all plans, programs and second programs. Other agents of the same kind read the pages and found mistakes, which were corrected. No person has checked them.
- Several tests on the Gulf of California came after others on the same whales. Their plans say what had been seen.
- Most distances come from GPS fixes at the surface. Off Dominica, distances are not known.
