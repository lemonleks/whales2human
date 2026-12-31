# T-2830 · Today's neighbour tells little about tomorrow's neighbour in a sperm whale family

**One day's company says only a little about another day's.** Whale A lay beside B on one day, and never beside C, though C of the same family was there too. When all three are photographed again off Dominica, A is beside B on about **44%** of those later days and beside C on about **34%**. If company were dealt anew each day, it would be 38 to 41% for both.

| | 1 to 14 days later | 251 days or more later |
| --- | --- | --- |
| **Verdict of the plan** | **UNDECIDED** | **YES, BUT SMALL** |

**The small yes over years held in the checks of a second agent.** It stays when four whales that our plan put into the wrong family are corrected, and when only whales with a published family are used. All of this is on the same photographs, so it shows a sound count and not a confirmed finding.

**One day is a poor guide to one later day.** It takes 0.5% off the error of a forecast for the next two weeks and 0.2% for later years. That does not speak against friendships: [strong made-up friends give only 2.8% and 1.3%](#what-the-forecast-can-and-cannot-say).

**That whales of one family prefer some members is known, and is not our finding.** It was [published before](#credit), partly from these same photographs. So was a lasting split of one family into two circles. New here is the size of the link from one day to a later one, with all three whales present both times.

@NikitaZhidkov with Claude Code (Opus 5.6) · [#2830](https://github.com/DenisSergeevitch/whales2human/pull/2830) · 25 December 2026 · [plan, public before the score](../../experiments/neighbour-again/plan.md) (`7b4d45275`) · [output](../../experiments/neighbour-again/score.txt) · [checks after the score](../../experiments/neighbour-again/after.txt) · [checks after the review](../../experiments/neighbour-again/after_review.txt) · [replay](../../experiments/README.md#todays-neighbour-and-tomorrows)

## How it was asked

Female sperm whales and their young live in families of about seven. At the surface they lie in small **clusters**, less than about 40 m from each other. Researchers off Dominica photographed their tails from 2005 to 2016 and noted who lay with whom ([S1645B](../../SOURCES.md#s1645b-dominica-sighting-records)).

- **Near (B):** shared at least one cluster with A that day.
- **Far (C):** of the same family and in clusters that day, but never in one with A.
- **The question:** on a later day with A, B and C all there, who shares a cluster with A?

Calves and full-grown males are left out. Young males still with their family are counted. A **case** is one whale A on one first day. Each first day has one vote.

**Chance.** Some whales are simply photographed in more clusters. So we dealt the whales of a family again among the clusters of each day, 1,000 times. Each whale kept its number of clusters.

## Result

| | 1 to 14 days | 251 days or more |
| --- | ---: | ---: |
| Cases, first dates | 375, 126 | 371, 137 |
| **Near whale beside A again** (dealt again) | **43.7%** (39.5%) | **44.1%** (40.6%) |
| **Far whale beside A** (dealt again) | **33.8%** (38.1%) | **35.3%** (40.4%) |
| Near over far | 1.29 | 1.25 |
| Difference over chance, points, 97.5% range | +8.5 (**−2.9** to +17.1) | +8.6 (+3.4 to +18.0) |
| p, dealt again | .003 | .001 |
| Beyond B's share with the other whales | +9.8 (+2.9 to +21.9) | +10.2 (+2.2 to +26.1) |
| Only company without a calf | +7.3 (−8.5 to +21.2) | +8.1 (+1.6 to +22.1) |

- **Days are undecided for one reason.** The range over chance touches zero when families are drawn again. Every other condition of a link was met. We do not read it as a yes.
- **The years pass every condition of a link.** Near is less than 1.5 times far, so the plan calls it small.
- A NO would have needed near to be surely less than 1.3 times far. It is not, in either window.
- A second agent wrote [its own program](../../experiments/neighbour-again/review_check.py) from the plan. It gives the same counts and shares, and chance, ranges and p close to these ([output](../../experiments/neighbour-again/review_check.txt)).

## Does it fade?

Not that we can see over all families. Points with 95% ranges, chance not taken off (at most 1.4 points).

| Days later | First dates | Near | Far | Difference |
| --- | ---: | ---: | ---: | ---: |
| 1 to 3 | 81 | 43% | 32% | +11 (+3 to +29) |
| 4 to 14 | 100 | 42% | 35% | +7 (−8 to +15) |
| 15 to 120 | 80 | 42% | 29% | +13 (+4 to +22) |
| 251 to 800 | 114 | 50% | 39% | +11 (+6 to +16) |
| more than 800 | 84 | 39% | 32% | +8 (−1 to +20) |

The ranges are wide. A fading by half would not show.

**Two families seem to go different ways** (looked at after the score, by the reviewer, few dates):

| Over chance, points (97.5%) | 251 to 500 days | 501 to 1,200 | more than 1,200 |
| --- | ---: | ---: | ---: |
| Family F | +6.0 (−2.8 to +12.9) | +3.8 (−1.9 to +11.4) | −4.3 (−10.4 to +1.1) |
| Family A | +9.6 (−9.5 to +27.7) | −3.0 (−26.4 to +21.7) | **+27.4 (+5.6 to +56.0)**, 15 dates |

- **F:** no link is shown over all later years together (near less far +0.9 points, −1.8 to +4.1, planned row). The points fall with time, as [Gero and others 2013](https://doi.org/10.1098/rspb.2013.1113) would lead one to expect.
- **A:** [Konrad and others 2018](https://doi.org/10.1098/rsos.180914) found two circles in this family, which follow two lines of mothers and stayed similar in 2005, 2010 and 2015.

## What else could explain it

| Other explanation | What we see |
| --- | --- |
| **A family is lastingly split into two lines of descent** | **A ready reading of the small yes,** published for family A. It is a kind of lasting company, not a rival to it |
| Some whales always lie in large clusters | The difference stays beyond B's own share |
| Two females look after one calf | For years it stays without calves. For days that is open |
| **A mother and her older young** | 12 of our 70 "grown" whales are males by the published table, mostly young ones still at home. Without them the years hold: +10.5 (+4.0 to +19.3), beyond B's own share +14.1 (+0.4 to +29.0). For days hardly anything is left beyond B's own share: +1.4 (−8.7 to +11.6). So days stay open, and mothers with grown daughters are not tested |
| The family travels in two parts, and the boat meets them at different hours | With all three photographed within an hour of each other on both days: years +8.7 (+2.4 to +18.0), days +7.0 (−3.2 to +16.1). So not only that |
| **We joined two families into one** | **It happened,** for three whales of D put in A and one single whale put in F. Corrected, both verdicts are the same ([below](#four-whales-in-the-wrong-family)) |
| The first day began a company | No sign of it. For pairs that share a cluster for the first time on record: days +4.2 (−19.1 to +19.4), years +0.9 (−4.8 to +13.1). Few cases |

**Following or lasting?** Looking back in time gives nearly the same (+11 and +7 points), as it must, since the same pairs of days are counted from the other end. That tells nothing.

## What the forecast can and cannot say

For every pair of a family on two days: are they together on the later one? The table shows how much of the squared error goes.

| Known | Days | Years |
| --- | ---: | ---: |
| Were they together on the first day? | 0.5% (−0.7 to +1.7) | 0.2% (−0.1 to +0.6) |
| How often on *all* days before it? | 3.1% (0.7 to 5.7) | 0.0% (−0.4 to +0.5) |
| What the first day adds to that record | 0.3% (−0.7 to +1.3) | 0.1% (−0.2 to +0.4) |

**The yardstick, made after the review.** The same score on made-up company, mean of 40 runs:

| Made-up company | Days: first day | Days: all days before | Years: first day | Years: all days before |
| --- | ---: | ---: | ---: | ---: |
| No friends | 0.3% | −0.2% | 0.0% | 0.0% |
| Weak lasting friends (near about 1.1 times far) | 0.5% | 0.3% | 0.0% | 0.4% |
| Middling (about 1.3 times) | 1.0% | 2.0% | 0.2% | 1.5% |
| Strong (1.7 to 1.8 times) | 2.8% | 7.9% | 1.3% | 6.0% |
| **The real whales** | **0.5%** | **3.1%** | **0.2%** | **0.0%** |

- **The first day's 0.5% and 0.2% cannot tell middling friends from none.** Even strong friends would give little, since one day shows little of a friendship. So this score is no evidence that whales have no friends.
- **It does say that one day is a poor guide** to who will lie beside whom, whatever the reason.
- Within two weeks a record over many days forecasts better, though still weakly. For later years the record gives nothing here. In four of five seas with middling *lasting* friends it gave 0.3 to 2.8%. So either the lasting part is weaker than that, or company changes over the years.

## Four whales in the wrong family

The published table gives 47 of our 70 whales a family under their own number. The plan put the other 23 into the family with which they were photographed in most years. A second agent found two faults in that:

- **Three whales of family D were put into A** (5973, 6069, 6087). The same table names them as D, in samples of skin that belong to one of two whales. In 2014 they were photographed near A and no listed whale of D was there, so A won by four years to three.
- **One whale that belonged to no family was put into F** (5988). [Gero and others 2014](https://doi.org/10.1111/mms.12086) saw it with F in 2007 and with J in 2008, and suggest that it was a young male on his own.

The two-whale samples name the family of 9 of the 23. So **56 of the 70 whales have a published family**, not 47. An earlier version of this page counted 47 and called the yes fragile for it. That was wrong. Over chance, 97.5% ranges, all after the score:

| Families | Days | Years | Years, beyond B's own share | Verdict, days and years |
| --- | ---: | ---: | ---: | --- |
| As planned, 70 whales | +8.5 (−2.9 to +17.1) | +8.6 (+3.4 to +18.0) | +10.2 (+2.2 to +26.1) | undecided; yes, but small |
| **The four corrected** | +8.3 (−2.8 to +16.7) | +8.4 (+3.5 to +17.9) | +10.1 (+3.3 to +25.9) | the same |
| **56 whales with a published family** | +8.8 (−2.1 to +17.7) | +6.2 (+1.7 to +16.2) | +7.9 (+1.8 to +23.9) | the same |
| 47 whales listed under their own number | +8.7 (−2.8 to +19.4) | +4.7 (+1.5 to +12.3) | +3.2 (−1.7 to +7.4) | undecided; **undecided** |
| Families F and U as one | +6.5 (−6.0 to +14.1) | +8.2 (+4.4 to +18.7) | +11.1 (+5.1 to +26.3) | the same |

So the small yes is lost only if the 9 whales known through two-whale samples are dropped too. The last row is there because F and U grew together and counted as one family by 2009 in [Konrad and others 2018](https://doi.org/10.1098/rsos.180914). We kept them apart, as the table does. Whale 5742 is in no table and was mostly seen with the three from D. With it in D as well, the years are +7.0 (+2.4 to +16.8), and the verdicts stay ([all variants](../../experiments/neighbour-again/review_attack.txt)).

## Where the yes is still weak

Chosen after the score, except the rows marked "planned". Chance is not taken off here (1.4 points for days, 0.2 for years), unless said.

| Left | Days, points | Years, points |
| --- | ---: | ---: |
| Without family F (planned, 95%) | +10.8 (−2.9 to +19.1) | +12.9 (+6.2 to +20.3) |
| Family F alone (planned, 95%) | +8.1 (−0.8 to +18.7) | +0.9 (−1.8 to +4.1) |
| First days 2005 to 2012 (planned, 95%) | +10.3 (+3.1 to +18.5) | +10.7 (+4.6 to +21.3) |
| First days 2014 to 2016 (planned, 95%) | +8.7 (−9.6 to +21.5) | −1.5 (−14.8 to +14.3), 21 dates |
| Weeks and families drawn at once (97.5%) | −7.0 to +23.7 | +1.0 to +23.8 |
| Any one whale left out | +8.1 to +11.9 | +7.1 to +10.7 |

- **Nine families, unevenly.** More than a third of the cases are of F. Family T has by far the largest difference over years among families with more than ten first dates (+26 points over chance). Without T it is +6.6. Two of the four whales that we added to T are confirmed there by the table. Over chance, 6 of 9 families lie above zero for days and all 9 for years, most on few dates.
- **A planned check tested nothing.** The row "without grown young whose number begins with that of another whale" was meant to take out mothers with their young. It removes one whale that is in no case, so it repeats the main numbers. Leaving out the males does part of the work. **Mothers with grown daughters are not tested at all.**

## Would the test have noticed more?

The whole rule was run on made-up company on the real days, once before the score ([output](../../experiments/neighbour-again/worlds.txt)) and once after with the mended program ([output](../../experiments/neighbour-again/worlds-mended.txt)). Any kind of YES, in both runs:

| Made-up company | Days | Years |
| --- | ---: | ---: |
| Strong lasting friends, near 1.7 to 1.8 times far | 97%, 92% | 97%, 95% |
| Middling, about 1.3 times | 57%, 48% | 77%, 63% |
| Weak, about 1.1 times | 5%, 3% | 15%, 12% |
| Strong lasting friends in family F alone | 2%, 0% | 2%, 7% |
| No lasting company, five kinds of sea, highest | 4%, 4% | 2%, 2% |

So strong lasting friendships through all families would hardly have been missed, and a weak link like the one seen often stays open. The rows with friends rest on 60 made-up seas each, so they can be off by some 10 points. The made-up seas did not include two families joined into one.

## Limits

- No sound, no cause, and nothing about who follows whom.
- A cluster is what the people on the boat wrote down. Some tails were never named.
- 44% and 34% belong to days on which at least three grown whales of a family were in clusters. Those are the more social days.
- Before the plan, a faulty first version of the made-up seas had shown us a difference of 2 points. The plan says why that was nearly all chance.
- **Rules that were in the program and not in the plan.** In the dealing, a whale is not put into two clusters within 15 minutes of each other unless it was. Without that, chance is 39.6% and 38.1% for days instead of 39.5% and 38.1%. In "without a calf", a whale seen only in clusters with a calf still counts as far (202 and 208 cases). Left out, there are 180 and 179 cases, days +7.9 (−7.3 to +28.9), years +8.0 (+1.1 to +25.6). The forecast adds 0.3 of a meeting on 2 days to each record, and its regression has a small penalty (0.01).
- **Small changes from run to run.** The program that made the committed score dealt the whales in an order that changed with every start. Chance, ranges and p moved by some tenths of a point, in single families with few dates by up to 3 points. Mended on 25 December, after the score. [The mended score](../../experiments/neighbour-again/score-mended.txt) replays to the letter and gives days +8.5 (−2.9 to +17.1), p .004, and years +8.7 (+3.5 to +18.2), p .001, with the same verdicts. The tables above keep the first score.
- One agent did the study, and another of the same model reviewed it. No person has checked it. The papers were read in parts.

## What to keep

- **For studies of who answers whom:** do not take the whale that lay beside the caller yesterday as "its friend". One day is a poor guide.
- **Do not call family members interchangeable either.** A link of about 1.3 times is seen over years and not excluded for days.
- **Next:** the same rule on named clusters off Dominica after 2016, or on families of another sea, with the lines of mothers known. If the link is a split by descent, it should vanish between whales of one line.

**Our parent study** off the Azores, [T-2799](https://github.com/DenisSergeevitch/whales2human/pull/2799) (open), asked if a whale that was near on one day is *there* again within two weeks: 33% against 13%. Here, once all are there, *beside* A: 44% against 34%. So the first day may tell more about who will be there than about who will be beside whom. The two were measured in different ways.

## Earlier company versus the latest neighbour

The [#3031 follow-up](https://github.com/DenisSergeevitch/whales2human/pull/3031) asks which cue wins when the two predictions disagree and all three whales are photographed again within 14 days. On 157 cases over 62 index dates, earlier history gave 33.6% equal-date hits and the latest neighbour gave 35.1% (−1.5 points, −21.2 to +11.5). The [exploratory comparison](../../experiments/recheck-photo-neighbour-history/result.md) leaves the better rule unresolved on these reused observations.

The [#3231 follow-up](../../experiments/recheck-dominica-company-marker-trios/result.md) compared earlier company with independently measured nuclear-marker similarity. On 246 disagreements the equal-date hit rates were 47.5% and 30.0% (+17.4 points, −10.1 to +40.1). The one-hour subset gave +4.0 points. Direction remains unresolved on these reused photographs.

The [#5180 follow-up](../../experiments/recheck-stale-trio-transitions/README.md) held current trio membership equal and compared the order of older observations with pooled partner frequencies. Only three exclusive returns had enough historical support, all from one unit. The comparison leaves the effect of order unresolved.

## Credit

Photographs, clusters and families: Christine Konrad, Timothy Frasier, Hal Whitehead, Shane Gero and the Dominica Sperm Whale Project ([photographs](https://zenodo.org/records/4937636), [families](https://zenodo.org/records/4932377), both CC0; [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), [S2511G](../../SOURCES.md#s2511g-dominica-family-table)).

**Known before, and not our finding:**

- Preferred partners inside a family ([Gero and others 2008](https://doi.org/10.1007/s00265-008-0645-x)).
- Company that resembles the next year's and changes with time ([Gero and others 2013](https://doi.org/10.1098/rspb.2013.1113)).
- Preferences "across hours, days and years" ([Gero and others 2015](https://doi.org/10.1016/j.anbehav.2015.01.008)).
- More company with closer kin, and two lasting circles in family A along two lines of mothers ([Konrad and others 2018](https://doi.org/10.1098/rsos.180914)). The plan had missed the second part.
- Who belongs to which family, and the two single whales ([Gero and others 2014](https://doi.org/10.1111/mms.12086)).
