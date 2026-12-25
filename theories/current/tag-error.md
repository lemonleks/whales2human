# T-2766 · Do errors of the satellite positions make, hide or shrink three results on companions?

**One of the three we cannot clear.** [T-2418](lost-and-found.md) asks whether tagged whales that lost each other meet again more often than by accident. It found 1.39 times accident. Most of its positions are from 2002 to 2005, and nobody has published how good they are. If the rough ones among them are as rough as they look, error may have made part of that surplus.

**The other two do not come from position error.** If anything, error made their numbers too low.

| Page | Its number | One more dose of error, as planned | The same, if 2002 to 2005 is rougher | What we say now |
| --- | ---: | ---: | ---: | --- |
| [T-2418](lost-and-found.md), do lost whales meet again more than by accident | 1.39 times accident | 1.40 | **1.57** | **Cannot tell** |
| [T-2496](passing-strangers.md), do strangers swim alike | +0.59 | +0.60 | +0.55 | Not made by error, perhaps a little too low |
| T-2496, how much more alike companions swim | +0.27 | +0.23 | +0.25 | Not shifted by error |
| [T-2551](next-collection.md), do near whales take one course in every sea | +0.90 | +0.84 | other seas, no change | **Too low.** About +0.92 to +0.94 without error, perhaps more |

A result that error makes should grow when we add more error. A real one should shrink.

**"Not shifted by error" does not mean "shown".** All three pages say "undecided", and they stay so. For T-2418 luck matters too: in made-up whales that meet only by accident, error moved the ratio of a single table by -0.47 to +0.42 (nine of ten tables). The whole surplus is 0.39.

**Do not use the DIVER file for such questions.** In that other public table of 2011, two places of one whale on one date lie 23 km apart.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2766](https://github.com/DenisSergeevitch/whales2human/pull/2766) · 25 December 2026, corrected the same day after review · [plan, public before the score](../../experiments/tag-error/plan.md) · [errors](../../experiments/tag-error/measured.txt) · [made-up whales](../../experiments/tag-error/test.txt) · [score](../../experiments/tag-error/output.txt) · [later checks](../../experiments/tag-error/after.txt) · [second program](../../experiments/tag-error/check.txt) · [review](../../experiments/tag-error/review_check.txt) · [rougher positions](../../experiments/tag-error/mixed.txt) · [replay](../../experiments/README.md#t-2766-errors-of-satellite-positions)

## Why this question

A satellite tag does not know exactly where its whale is. The three pages call two whales "together" or "near" within 16 or 20 km and "lost" beyond 40 km. If a position is off by 30 km, a whale that never left its companion looks lost, and found again the next day. None of the pages had measured how far off their positions are.

## How far off are they?

In 2011 and 2013 many tags gave two kinds of position: GPS, good to well under a kilometre most of the time, and Argos, worked out by a satellite from the tag's radio signal. Argos positions come in classes, from 3 (best) down to 0, A and B. For 2011 and 2013 the pages leave out A and B.

| Gulf of Mexico, 2011 and 2013 | Off by, median | 95% within | Over 16 km | Positions |
| --- | ---: | ---: | ---: | ---: |
| Argos class 3, 2, 1, 0 (Mk10, a tag with archive) | 0.5, 1.2, 3.1, 5.2 km | 2, 4, 7, 17 km | 0, 0, 0.4, 5.4% | 979 |
| Argos classes 0 to 3, ST15, the kind of tag used in 2002 to 2005 | 1.1 km | 14 km | none | 35 |
| **ST15, class B** | **24 km** | **64 km** | **65%** | **17** |
| GPS with 4 satellites, jump against the next fix | 0 km | 0.7 km | 1.1% | 855 |

The team that tagged these whales [measured the same in 2020](https://doi.org/10.1186/s40317-020-00207-x), with like results. New here is what it does to a pair.

| One whale, treated by the programs as two whales | Days | Apart, median | Over 16 km | "Losses" of itself | Movement agrees with itself |
| --- | ---: | ---: | ---: | ---: | ---: |
| Two tags on one whale, 5 whales of 2011 | 86 | 4.8 km | 9% | 0 | +0.95 |
| Argos beside GPS on one tag, 17 whales | 390 | 3.2 km | 2% | 0 | +0.95 |

- **No loss in 86 days is weak proof.** Up to 3.4% of days could still bring one (95%). On the 889 days together in T-2418 that would be up to 30 of its 117 losses.
- **Errors do not last.** After two hours the next error is a new one (-0.07 to +0.02).
- **Two whales do not share an error,** not even when one satellite places both at once (+0.01, -0.20 to +0.19, 269 pairs). A shared error is the only kind that could make two whales look alike. This was measured in the Gulf of Mexico only.

## The years 2002 to 2005

103 of the 117 losses in T-2418 and 31 of its 38 meetings are from these years. The public table gives no class.

**Our plan took too much for granted.** The [project's report](https://espis.boem.gov/final%20reports/4444.pdf) (pages 103 and 104) says that half of the kept positions were of class 1 or better. We took the other half for class 0. But the report puts classes 0, A, B, Z and X into one group, "low quality", filters them by speed, and names none that was left out. The review found this.

So we drew the lower half again, from classes 0, A and B in the shares that ST15 tags had in 2011 (72, 21 and 59 positions). Then 14% of all errors exceed 16 km.

**The tracks themselves look that rough.** We measured how far each position sticks out from the line between its two neighbours, 4 to 36 hours away on either side. Beside it: GPS tracks of 2011 and 2013 read at the same gaps, with each kind of error added.

| | Median | Over 30 km | Over 40 km |
| --- | ---: | ---: | ---: |
| **2002 to 2005**, 38 whales, 432 positions | **17.4 km** (14.8 to 19.3) | **15.5%** (10.7 to 20.0) | **6.9%** (4.7 to 9.9) |
| GPS, no error | 12.9 km | 6.0% | 1.9% |
| GPS, lower half is class 0 (plan) | 14.6 km (13.2 to 16.0) | 9.4% (7.9 to 11.7) | 2.8% (2.2 to 3.6) |
| **GPS, lower half is 0, A and B** | **16.5 km** (15.2 to 17.8) | **16.9%** (16.1 to 18.8) | **7.3%** (6.7 to 8.1) |
| GPS, the same, but class B as good as on the Mk10 tag | 14.8 km (13.2 to 16.3) | 9.9% (8.1 to 12.3) | 3.1% (2.3 to 3.9) |

This speaks for the rougher mix, but does not prove it. Whales that swam faster or turned more in 2002 to 2005 would look the same. The class exists: the [archive's description](https://seamap.env.duke.edu/dataset/810/html) lists it (`loc_class`) and says that such columns come from the data provider.

## What the error does to the three results

**The real tables.** Each position got one, two or three more errors of the same kind, 100 tables each.

| More doses | T-2418, planned | **T-2418, rougher** | T-2496 strangers, planned | T-2496 strangers, rougher | T-2496 surplus, planned | T-2496 surplus, rougher | T-2551 average |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0, as published | 1.39 | **1.39** | +0.59 | +0.59 | +0.27 | +0.27 | +0.90 |
| 1 | 1.40 | **1.57** | +0.60 | +0.55 | +0.23 | +0.25 | +0.84 |
| 2 | 1.47 | **1.83** | +0.56 | +0.50 | +0.24 | +0.28 | +0.82 |
| 3 | 1.50 | **2.11** | +0.53 | +0.47 | +0.26 | +0.30 | +0.78 |
| Carried back to no error | 1.35 | **1.12 to 1.25** | +0.63 | +0.63 to +0.65 | +0.25 | +0.24 to +0.25 | +0.93 to +0.94 |
| A change that matters (plan) | 0.15 | 0.15 | 0.10 | 0.10 | 0.10 | 0.10 | 0.05 |
| Rule of the plan | stands | **cannot tell** | stands | weakened | stands | stands | weakened |

The planned columns are the score fixed beforehand. The rougher ones were added after the review.

- **T-2418.** With the rougher mix the ratio climbs with every dose. In nine of ten tables one dose gives 1.19 to 2.08. The rule still says "cannot tell" and not "inflated", because in made-up whales that meet by accident error does not raise the ratio (1.01 without, 0.98 with).
- **How error can make reunions.** It needs companions that never part. In made-up groups of that kind the rougher mix lifts the ratio from 0.76 to 2.18. Real whales probably do some of both.
- **T-2496.** Of the steps counted as "strangers", 88% keep that name after one more planned dose, and almost none turn into "companions". Mixing up the two is not why strangers look alike.
- **T-2551.** Its average is over seas outside the Gulf of Mexico, so 2002 to 2005 does not enter. By the plan only "weakened" or "cannot tell" were still possible here, because the effect in made-up whales (-0.12) was already past the limit.

**Made-up whales, before the plan.** We know which of them keep company. The unchanged programs of the pages scored them with and without the planned error.

| | Without error | With error |
| --- | ---: | ---: |
| T-2418, whales that meet by accident only | 1.07 times | 1.03 |
| T-2418, lost whales sometimes turn back | 2.07 | 2.05 |
| T-2496, strangers, company and place mixed | +0.57 | +0.49 |
| T-2496, surplus of companions | +0.41 | +0.39 |
| T-2551, near whales move alike, two strengths | +0.96, +0.88 | +0.84, +0.76 |

## Other seas

Off California all positions are GPS. Off the Azores the authors' model gives itself an error of 5 to 6 km (median). **Azores 2024** goes from +0.54 to between +0.57 and +0.72 when error is taken out, depending on whether errors last a day or not. It stays the lowest season.

**Off the Bahamas** nothing can be compared with GPS, so the plan borrowed the errors of the Gulf of Mexico. The satellite company also gives each position an ellipse of its likely error. Those are larger: 20% exceed 16 km and 10% exceed 40 km.

| Errors off the Bahamas | T-2551 after one more dose | Without error |
| --- | ---: | ---: |
| Borrowed from the Gulf (plan) | +0.84 | +0.93 to +0.94 |
| From the ellipses as given | **+0.79** | +0.92 to +0.93 |
| Ellipses scaled to the true errors in the Gulf | +0.82 | +0.92 to +0.93 |

The ellipses overstate class 0. In the Gulf they say 18.6 km where GPS shows 5.2 km. Class by class they are about as large in both seas, which is the best support we have for borrowing. The direction is the same in all three rows, only the size differs.

## How firm is the word "undecided"?

We asked that at least 80 of 100 tables with one more dose give the same word.

| | Planned | Other random draws (review) | Rougher 2002 to 2005 |
| --- | ---: | ---: | ---: |
| T-2418 | 79 | 74 | 69 |
| T-2496 | 79 | 81 | 73 |
| T-2551 | 64 | 60 | no change |

It is shaky for T-2551, where the rest say "general". For the other two it sits on the line, and another set of draws can put it on either side.

## More checks

All chosen after the score, except the first line.

- **Errors that last a whole day** (planned variant): T-2551 without error +0.92 instead of +0.93, no other change.
- **Without the coarsest known positions** (Argos class 0, GPS with 4 satellites): 1.30 times accident, strangers +0.56, companions +0.30 more, average +0.94. This does nothing for 2002 to 2005.
- **With errors from the 35 ST15 positions alone:** 1.39 times accident, strangers +0.60. The planned errors for 2002 to 2005 come to 96 to 97% from the other tag, the Mk10.
- **How blind is the rule for T-2418?** In made-up groups that never part, with 5% of positions some 50 km off, the ratio is 2.24, and the rule still calls the number good in 19 of 60 tables. With 2% such positions the ratio is 1.04.
- **A second program** with its own errors and the second programs of two pages gives 37.1 meetings (here 37.1), strangers +0.58 (+0.60) and companions +0.83 (+0.83) after one planned dose.

## What the DIVER file can and cannot carry

One place per tag and day, without hour, class or error, 25 tag numbers. Three numbers stand for whales that wore two tags by the other archive.

| Tag number | Dates with two places | Apart, median |
| --- | ---: | ---: |
| 008 | 24 | 30 km |
| 009 | 29 | 18 km |
| 013 | 24 | 24 km |
| All three | 77 | 23 km |

- **Part of this may be swimming.** The two places can belong to different hours. By GPS one whale is a median 11 km from itself at two random moments of a date.
- **If all of it were error,** T-2418 on such a table would show about 1.8 times accident instead of 1.4.
- **One tag better than the other?** Shown for 009 only: one of its tags is off by 9 km from GPS and good Argos, the other by 19 km.
- **Some numbers repeat each other.** 043 has the same places as 014 on all ten common dates, and 039 repeats one tag of 009. They are not close companions.
- A fourth number, 001, also gives two places on a date, 44 km apart. No archive we have says that this whale wore two tags.
- **It can carry** where whales were within some 50 to 100 km, by the week or month. **It cannot carry** who was near whom, who lost whom, or a course over one day.

## Limits

- **The class of the positions of 2002 to 2005 is not known.** The verdict on T-2418 hangs on it.
- The very rough class B rests on 17 positions of 2011. The team's speed filter would have removed some of the worst, and we left it out when adding errors, so 1.57 may be too high.
- Errors carried back to zero are a rough guide. In made-up tables of T-2418 that figure misses by up to half a unit. For T-2551 it fell short by 0.06.
- Limits, shares and settings of the made-up whales are our choices.
- The whales are the ones already scored. This is no new evidence about whales, and no sound is involved.
- One agent did the study and another of the same model reviewed it. @DenisSergeevitch [recomputed the main numbers](https://github.com/DenisSergeevitch/whales2human/pull/2766#pullrequestreview-6502060923) of the first version. No person has checked the corrected one.

## Corrected after review

25 December 2026. The first version said "They do not make any of the three" and "The number stands" for T-2418. **Both are withdrawn.**

- **From the review by a second agent:** the unknown classes of 2002 to 2005, the Mk10 share of the errors, the bound beside "no loss", the blind spot of the rule, and the DIVER section. That one had called one of two tags "fair" and the other "rough" for three whales. Sorting any two distances gives such a table. It had also set 2.1 times accident beside 23 km. That figure belongs to 27 km.
- **From @DenisSergeevitch:** luck in one table can explain the whole surplus of T-2418, the ellipses off the Bahamas, and the missing link to the DIVER table.
- **Found while correcting:** the tracks of 2002 to 2005 look as rough as the rougher mix, and with it the strangers of T-2496 come out as weakened.
- "At least +0.93" for T-2551 became "about +0.92 to +0.94, perhaps more".

The first outputs are unchanged.

## What follows

**Get the class of each position of 2002 to 2005 from the data provider** and score T-2418 again without class B. If the ratio falls towards 1, the surplus was error.

A new test that sorts tagged whales by distance should first ask how far one whale lies from itself in that very table.

## Data and replay

Files as pinned in [T-2551](next-collection.md) ([S2551G](../../SOURCES.md#s2551g-gulf-of-mexico-positions), [S2551B](../../SOURCES.md#s2551b-bahamas-positions), [S2551A](../../SOURCES.md#s2551a-azores-modelled-tracks), [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags)) and [DIVER](../../SOURCES.md#s2766d-diver-sperm-whale-tags). No source rows are included. The method of further doses is by [Cook and Stefanski (1994)](https://doi.org/10.1080/01621459.1994.10476871). [Commands](../../experiments/README.md#t-2766-errors-of-satellite-positions).
