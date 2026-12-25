# T-2828 · Off north Iceland a humpback's former neighbour is there again years later about as often as a far one. What that says about the sperm whale number

**Over years the scale holds, by the rule fixed before the score.** Two animals are photographed near each other on one day. When one of them is seen again eight months or more later, how often is the other one there that day, compared with an animal that was 8 km or more away on the first day?

| Seen again after 251 days or more | Near on the first day | Far on the first day | Difference | Verdict of the rule |
| --- | ---: | ---: | ---: | --- |
| Killer whales, North Pacific | 45% | 15% | **+31 points** | YES |
| Sperm whales, Azores ([#2799](https://github.com/DenisSergeevitch/whales2human/pull/2799)) | 22% | 9% | **+13 points** | YES |
| Humpback whales, north Iceland | 3.7% | 3.3% | **+0.4 points** (−1.1 to +2.2) | **UNDECIDED** |

UNDECIDED means that we do not say "humpbacks have no lasting company". Loose company would mostly be missed: in made-up seas where groups were together on half of their visits, the rule gave humpbacks a plain YES over years in 5 of 40 runs, and a YES of any kind in 13.

**So boats and places need not make a number as large as the sperm whales'.** Off north Iceland they make a few points at most over years. A direct look, added after the review, says the same of the sperm whales' own waters: whales photographed at the same place on *other* days return with A hardly more often than whales from 8 km away, [+0.2 to +1 point over years](#what-the-place-alone-makes).

**Within two weeks the question stays open.** Humpbacks come out lower than sperm whales, +5 against +21 points, but not by the margin we had asked for. And humpbacks photographed *close* together do turn up on the same day again for some three days. We saw that only after the score.

@NikitaZhidkov with Claude Code (Opus 5.6) · [#2828](https://github.com/DenisSergeevitch/whales2human/pull/2828) · 25 December 2026 · [plan, public before the score](../../experiments/two-yardsticks/plan.md) (`877d3f004`) · [output](../../experiments/two-yardsticks/score.txt) · [checks after the score](../../experiments/two-yardsticks/after.txt) · [after the review](../../experiments/two-yardsticks/after_review.txt) · [replay](../../experiments/README.md#t-2828-two-yardsticks) · [what the review changed](#what-the-review-changed)

## Why we asked

#2799 found that a sperm whale once photographed beside another is there again on 33% of that whale's later days within two weeks, and on 22% after eight months or more. A far whale of the same first day is there on 13% and 9%. A doubter can say: whale-watching boats return to the same corner of the sea, so whales of one corner return together by themselves.

Two species with known company can test that. **Killer whales** often stay in one family for life. **Humpbacks** on feeding grounds mostly keep short company, though some females meet again for up to six summers ([Ramp and others 2010](https://doi.org/10.1007/s00265-010-0970-8)), and one study describes two sets of humpbacks that lasted almost three decades in an Alaskan sound ([von Ziegesar and others 2020](https://doi.org/10.1101/2020.03.02.972828), preprint). If the rule measures company, killer whales come out high and humpbacks low. If it measures boats, humpbacks come out as high as sperm whales.

## The test

- **Same program as #2799**, copied byte for byte before the score. **Near:** photographed within 30 minutes and 3 km of animal A. **Far:** same area and day, always 8 km or more from A.
- **New tables:** 11,200 photographs of 2,056 named humpbacks and 4,374 of 754 named killer whales, from [Happywhale](https://happywhale.com).
- **The scale:** near minus far, in points. On made-up animals the *ratio* near to far did not read alike in the three tables, points did for sperm whales and humpbacks.
- **"The scale holds"** needed a YES for killer whales and humpbacks below three quarters of the sperm whale number, with the whole range. In made-up seas where all three species had the *same* company this never came in 240 readings. Where humpbacks had looser company it came in 28 to 40 of 40 runs.

## Result

Shares are of the later days on which A is seen. "There" means photographed anywhere in the table that day, not side by side.

| | Killer whales | Sperm whales | Humpbacks |
| --- | ---: | ---: | ---: |
| **1 to 14 days later:** cases, first dates | 183, 58 | 196, 97 | 596, 199 |
| Near, far | 56%, 18% | 33%, 13% | 27%, 22% |
| Difference (97.5% range) | +38 (+26 to +57) | +21 (+12 to +33) | +5 (−2 to +12) |
| Only when A is 8 km or more from its first place | +43 (+30 to +61) | +19 (+10 to +33) | −1 (−9 to +9) |
| Verdict of the rule | YES | YES | **NO** |
| **251 days or more later:** cases, first dates | 278, 65 | 419, 165 | 457, 170 |
| Near, far | 45%, 15% | 22%, 9% | 3.7%, 3.3% |
| Difference (97.5% range) | +31 (+20 to +40) | +13 (+8 to +18) | +0.4 (−1.1 to +2.2) |
| Only when A is 8 km or more from its first place | +30 (+19 to +39) | +14 (+9 to +19) | 0 (−3 to +2) |
| Verdict of the rule | YES | YES | UNDECIDED |

**NO means "less than twice as often", not "no link".** For humpbacks within days three checks point to a weak one: names exchanged within the day (p .010, the plan asked for .025 or less), the count beyond the other animal's own rate (+6 points, +2 to +14), and the look back in time below.

| Humpbacks less sperm whales, points | 1 to 14 days | 251 days or more |
| --- | ---: | ---: |
| Difference (97.5% range) | −15 (−29 to −3) | −13 (−18 to −7) |
| Less three quarters of the sperm whale number: must lie below zero | −21 to **+0.5** | −14 to −5 |
| **Reading of the plan** | **OPEN** | **THE SCALE HOLDS** |

We had guessed 25% and 17% for humpbacks within days and 8% and 6% over years, 50% and 15% and then 40% and 10% for killer whales. The order is right. Humpbacks came back together over years only half as often as guessed.

**Looking back in time** gives nearly the same: earlier days within two weeks +34 points for killer whales, +16 for sperm whales and +8 (+3 to +13) for humpbacks. Over years +25, +12 and +0.6.

**It does not hang on one part of the data.** Without the month, the family or the animal that carries most, humpbacks stay between +4 and +7 points within days and at or below +1 over years. Killer whales stay at +28 or more, also without south-east Alaska.

## Could something else make this?

| Doubt | What we see |
| --- | --- |
| Humpbacks simply do not come back, so nothing could show | Only animals that were themselves seen again, 285 cases: near 7.5%, far 6.6% (+1, −2 to +5). Sperm whales: 28% and 18% |
| Humpbacks are photographed too rarely | In made-up seas with steady groups, in the real Icelandic days and name counts, the rule said YES for years in 40 of 40 runs |
| The humpback table covers fewer years | From 251 to 800 days only: humpbacks +0.7, sperm whales +14 |
| Near is too wide for humpbacks | Over years also nothing at 10 minutes and 500 m: +1 (−2 to +4). **Within days it matters, see below** |
| Sperm whale pairs came from one collection of photographs, humpback pairs could not be sorted so | Without that rule for sperm whales, the years reading is the same (−14 to −7). **The days reading would just pass (−21 to −1). We keep OPEN** |
| Killer whales: one photograph names a whole group | Without pairs of the very same minute and place +33 and +28 points |
| Killer whales: fish eaters and seal hunters do not mix, so far animals may belong to another kind | **Not the reason, by the names in the table.** Far animals of A's own kind only: +37 (+9 to +59) within days, +27 (+11 to +43) over years. See below |

**Killer whale kinds, corrected.** Our plan said that the table does not tell fish eaters from seal hunters. That was wrong: the names do. Names that begin with T, AT or CA, or carry "Bigg's KW", are seal hunters. "SRKW" and pod letters such as AG or AJ are fish eaters. "ETPKW" is a third set, from the tropics. Sorted by the published catalogues ([credit](#credit)), 600 of 754 animals have a known kind. All 3,333 near pairs with both kinds known are of one kind, and so are 588 of 645 far pairs. The row above, chosen after the score, rests on 84 cases of 27 dates and 153 cases of 33 dates (97.5% ranges). Most are seal hunters. Fish eaters alone are too few to tell (15 and 35 cases).

### What the place alone makes

Added after the review, 95% ranges. We took animals that were *not* there on the first day but were photographed there 3 to 30 days from it. Do those from A's own spot (3 km) return with A more often than those from 8 km or more away?

| Near less far, points | 1 to 14 days | 251 days or more |
| --- | ---: | ---: |
| Humpbacks, only animals never seen near A | +1.8 (−0.2 to +4.2) | +1.6 (+0.8 to +3.1) |
| Humpbacks, all such animals | +2.9 (+0.7 to +5.4) | +2.0 (+1.2 to +3.4) |
| Sperm whales, only animals never seen near A | +2.1 (−0.4 to +6.2) | +0.2 (−0.1 to +0.5) |
| Sperm whales, all such animals | +7.2 (+2.8 to +15.2) | +1.0 (+0.1 to +1.9) |
| *Sperm whales, near and far on the first day itself, as planned* | *+21* | *+13* |

The first and third rows may be a little low, since they leave out anyone ever seen near A. The others are too high as a measure of place, since real companions are among them. **Over years the place makes no more than about two points for sperm whales, not thirteen.** Within two weeks it may make more. For killer whales the same rows give +4 to +10 points on 17 to 20 dates, too few to read.

**A stricter look at the place.** We took the spot where A was seen later, and B's share on other days on which somebody was photographed within 3 km of that spot, but A was not. What is left beyond that (95% ranges):

| | 1 to 14 days | 251 days or more |
| --- | ---: | ---: |
| Killer whales | +49 (+24 to +110), 21 dates | +35 (+26 to +45) |
| Sperm whales | **+8 (−6 to +24)**, 54 dates | +14 (+10 to +19) |
| Humpbacks | +1 (−5 to +10) | +1 (−1 to +3) |

**So for sperm whales the yes over years stands this look, the one within two weeks is not clear in it.** This row was planned, but would have had a vote only if humpbacks had come out high. Its error rate is not known, and it is not part of #2799.

## Humpbacks close together: company for a few days?

**Chosen after the score, so only a lead.** Three kilometres is wide for humpbacks. Ramp and others counted two as together only within two body lengths. And for one of the two fjords used here company of weeks to months is on record: a report by the whale-watching firm [Elding](https://eldingresearch.com/_files/ugd/269b43_2c2da4bf68f2459c87198f17cd0f6a11.pdf) describes one to six humpbacks together in Eyjafjörður "for periods lasting a couple of hours to a couple of months". Six named ones kept company from 15 September to 3 October 2016, and two of them on and off for about three months. Taking as near only those photographed within 10 minutes and 500 m:

| Days later | First dates | Near | Far | Difference (95% range) |
| --- | ---: | ---: | ---: | ---: |
| 1 | 47 | 44% | 22% | +23 (+3 to +42) |
| 2 to 3 | 52 | 39% | 13% | +26 (+9 to +41) |
| 4 to 7 | 61 | 18% | 17% | 0 (−10 to +10) |
| 8 to 14 | 66 | 13% | 7% | +6 (−2 to +15) |
| 251 to 800 | 73 | 4.5% | 3.5% | +1 (−2 to +5) |

This looks like company that on average lasts some days and is mostly gone after a week. It is an average over all close pairs and does not speak against single lasting ones like those of the Elding report. In Ramp's whales company also fell fastest in the first ten days. **But the place is not excluded:** with A 8 km or more away +9 points are left (−5 to +23), and in the stricter look +6 (−8 to +20). Mothers with calves may be among them, the table does not say.

## Limits

- **One ground each, and mostly different years.** 590 of 596 and 450 of 457 humpback cases lie off north Iceland, 407 of 419 sperm whale cases over years off the central Azores. Of the first days over years, 390 of 457 are from 2022 or later for humpbacks and 409 of 419 from before for sperm whales. Habits of photographing and matching may differ. This is no verdict on humpbacks elsewhere.
- **It weakens one doubt, not all.** On made-up animals that keep to corners, place alone made less than one point over years for sperm whales and humpbacks. So a humpback number near zero was the likely outcome, and this was a mild test. Nor can humpbacks show that sperm whales do not share a liking for the same moving food, or tell what kind of tie brings them back together.
- **We do not say that killer whales keep closer company than sperm whales.** They came out higher, but in made-up seas with equal company they did so too in half to nine tenths of the runs, because whole groups are photographed.
- **The killer whale YES within days is weak alone.** Where each made-up animal kept to its own corner, a plain YES came falsely in 9 of 90 runs within days and 1 of 90 over years. Our reading also accepts "YES, place not excluded". With it the counts are 21 and 5 of 90. The real result was the plain YES both times.
- "Not there" means not photographed, not named or not sent in. Half of the humpbacks and a third of the killer whales were seen on one date only and tell nothing.
- One agent wrote plan and programs. A second agent of the same model wrote [its own program](../../experiments/two-yardsticks/review_check.py) from the plan's text and got the same cases, dates, shares and readings ([output](../../experiments/two-yardsticks/review_check.txt)). @siriusfreak [reports](https://github.com/DenisSergeevitch/whales2human/pull/2828#issuecomment-8056554049) an independent reconstruction of the draft with the same six counts, shares and readings. That audit does not cover the checks added after the review. The made-up seas were not run again.

## What to keep

- **For #2799 over years, boats and place are now a weak explanation.** Its two-week number still needs a table with every trip on record.
- **Compare species in points, and try the scale on made-up animals first.** The ratio looked natural and misled.
- **Look into the names before calling a rival untestable.** Ours held the kinds of killer whale all along.
- **Next:** humpbacks by the closer "near", planned beforehand, on another feeding ground.

## One sentence of the plan that can be read in two ways

The plan says: "Each first day has the weight of its animals that are seen again." The program gives each *case* one divided by that number, so that all first days count about alike. Read literally, a day with more returning animals counts more. A reader with the plan alone would then get:

| Near, far and difference in points | 1 to 14 days | 251 days or more |
| --- | ---: | ---: |
| Killer whales | 60%, 20%: +40 | 42%, 13%: +29 |
| Sperm whales | 41%, 24%: +17 | 23%, 12%: +11 |
| Humpbacks | 29%, 23%: +6 | 4.4%, 4.4%: 0 |
| Humpbacks less three quarters of the sperm whale number | −17 to +6 | −12 to −5 |

The numbers of cases, the order and the two readings stay: open within two weeks, below the line over years. **But sperm whales would lose their plain YES.** The rule asks for near at least twice far, and here it is 1.7 and just under 2 times. That touches #2799, whose program weighs in the same way. Found by the reviewer, counted again by us ([output](../../experiments/two-yardsticks/after_review.txt)). We did not run every condition of the rule on this reading.

## What the review changed

**25 December 2026, audit by @siriusfreak** of the draft (`c758957d`), in a [comment](https://github.com/DenisSergeevitch/whales2human/pull/2828#issuecomment-8056554049). It asked for no change in substance. The six counts and shares and both readings were found again. Two of its points we took up: its table from GBIF gave every result but not our checksums, so [fetch.py](../../experiments/two-yardsticks/fetch.py) now says exactly how the files are written. And the humpbacks remove one simple explanation, returning boats, not shared prey or social ties in general. The days stay OPEN.

**25 December 2026, review by a second agent** of the same model. No planned number and no verdict changed. What we say about them did.

- **Titles.** They said that humpbacks "do not come back with a companion after years". The rule said UNDECIDED, on one ground.
- **Killer whale kinds.** We had called this rival untestable. The names tell the kind, and the row is new.
- **Place without company** is the reviewer's idea and new. We added killer whales to the output, and the count with nobody left out.
- **"A test that could have broken it"** was too strong and is gone.
- **Two earlier reports of longer humpback company** were missing: Elding and von Ziegesar.
- **The weight in the plan, the hints of a weak humpback link within days, the second count of false YES and the different years** are now named.
- **The reading for days sits on its line.** The upper end was +0.5 in the score. With 40,000 draws it lies between 0.0 and +0.4 in eight tries. OPEN stays.
- **The score did not repeat to the last digit**, because one loop ran in another order each time. #2799 had the same fault, and we took over its corrected line. The [new output](../../experiments/two-yardsticks/score_again.txt) repeats. It differs from the [first](../../experiments/two-yardsticks/score.txt) by at most 0.3 points in some ranges, and in two p values (.0134 for .0100, .2586 for .2610).
- **The input tables** can now be made again. On 25 December `fetch.py` gave the same three files, byte for byte.

## Credit

Photographs and names: the contributors of [Happywhale](https://happywhale.com) and Ted Cheeseman (2026), [Humpback whale in Arctic Ocean](https://doi.org/10.82144/59b35120), [Killer whale in North Pacific Ocean](https://doi.org/10.82144/1131e581) and [Sperm whale in North Atlantic Ocean](https://doi.org/10.82144/7629ad4a), version 1.5.0, OBIS-SEAMAP, read through GBIF, CC BY-NC 4.0 ([S2828H](../../SOURCES.md#s2828h-named-humpbacks-and-killer-whales-of-happywhale)). We publish counts only. Humpback company: [Ramp, Hagen, Palsbøll, Bérubé and Sears 2010](https://doi.org/10.1007/s00265-010-0970-8), [Weinrich 1991](https://doi.org/10.1139/z91-425), [Wray and others 2021](https://doi.org/10.1371/journal.pone.0245409), [von Ziegesar, Gill and Goodwin 2020](https://doi.org/10.1101/2020.03.02.972828) and the [Elding report](https://eldingresearch.com/_files/ugd/269b43_2c2da4bf68f2459c87198f17cd0f6a11.pdf), which names no author. Killer whale families: [Parsons and others 2009](https://doi.org/10.1016/j.anbehav.2009.01.018), [Baird and Whitehead 2000](https://doi.org/10.1139/z00-155), [Nielsen and others 2023](https://doi.org/10.1098/rspb.2023.0139). Killer whale names: the [field guide of the California Killer Whale Project](https://californiakillerwhaleproject.org/_files/ugd/b85107_dd516b5387b247988802edac6a969c30.pdf) for CA numbers, and [Matkin and others 2014](https://doi.org/10.1111/mms.12049) and the [NOAA stock report](https://fisheries.noaa.gov/s3/2023-08/Killer-Whale-AK-Resident-2022.pdf) for the pods of Alaska. We read the abstracts and searched parts of the text, not every paper in full.
