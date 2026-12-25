# Plan · Did whalers meet more sperm whales at some phases of the moon?

Frozen before any sighting was compared with the true moon. Owner @NikitaZhidkov, with Claude Code (Claude Opus 5.6). 24 December 2026.

**Question.** Does the share of days on which American whaling ships met sperm whales change with the phase of the moon, and if so, by how much?

**Why here.** Whales near each other do things together, and we often cannot tell company from a shared cause. The moon is a shared cause with exact dates. Many squid rise and sink with moonlight, and sperm whales eat squid. If the moon moves sperm whales' days, every page that finds whales alike over days needs it as a control. If it does not, that worry can go.

**Closest results.**
- Holm and Jonsgård 1959 (*Norsk Hvalfangst-Tidende* 48, 161 to 182): Norwegian catches in the Antarctic were largest near ocean banks at **new and full** moon and smallest under the waning moon. We could not open the paper. We take this from [a later report](https://icrwhale.org/pdf/SC037167-172.pdf) that cites it. It is the only test on whaling records we found. No test on the American logbooks turned up in OpenAlex, two web searches, or this project.
- [Whitehead 1996](https://doi.org/10.2307/5778): signs of feeding off Galápagos did not follow the moon in four seasons.
- Recorders on the sea floor disagree: [13 Pacific places](https://doi.org/10.3354/esr00960), no common pattern; [Ireland](https://doi.org/10.3354/meps13594), 3 of 13 places and in opposite directions; [South Africa and Antarctica 2026](https://doi.org/10.3389/fevo.2026.1918874), quarter moon at some places.
- [Wright 2005](https://doi.org/10.1111/j.1748-7692.2005.tb01214.x): fewest strandings at full moon. [Tagged males off Alaska](https://doi.org/10.3389/fmars.2024.1394687): dives deeper at quarter moon.
- Here: [T-1365](../../theories/failed/moon.md), calls and the moon on 383 dates, not supported. [T-1834](../../theories/current/whalers.md), T-2425 and T-2609 use whaling logbooks for other questions.

**Rivals and what separates them.**

| Explanation | Sperm whales | Baleen whales in the same logs |
| --- | --- | --- |
| The moon moves the whales or their food | follow the moon | follow it less, or otherwise |
| Crews watch longer, or write more, by moonlight | most at full moon | the same curve |
| Sundays, month ends, seasons, good grounds, runs of good days | no more than with a false month | the same |

Baleen whales may have moon habits of their own. Equal curves therefore mean "cannot tell", not "crew".

## Data

American Offshore Whaling Logbook Data, version 16 September 2025, [whalinghistory.org](https://whalinghistory.org/av/logs/aowl/), CC BY 4.0. File `aowl_20250916.txt`, SHA-256 `11a186efd72cc9d6dc2313c3e40c593ff0d5c0e0d86a57443567a8c62609676e`, 468,249 rows.

**Days without whales are in the table.** Maury's helpers (1850s) and the Census of Marine Life team (2000 to 2010) entered one row per day at sea, with "NoEnc" when no whale was noted: 305,421 days without an encounter of 344,035 in the first, 85,877 of 103,405 in the second. The archive says that Maury's helpers often skipped the start of a voyage and days in closed seas. Townsend (1930s) copied only days with a catch.

| Set | Voyages | Ship-days | Days with sperm whales | With baleen whales |
| --- | ---: | ---: | ---: | ---: |
| **Daily logs**: Maury and Census | 754 | 442,683 | 14,210 | 38,206 |
| **Catch charts**: Townsend, held out | 627 | 393,972 from first to last catch | 8,006 | 5,526 |

- Nine voyages stand in both daily sources: the Census rows are used. Townsend voyages that are also in the daily logs are left out (68 of 695), so the two sets share no voyage. They do share seas and years.
- Other small sources in the file (British logs, corrected right whale strikes, 2,195 rows) are not used. Five Townsend rows have no valid date.
- Encounter = "Sight" or "Strike". Several rows of one day count once.
- Baleen = Right, Whale, Finback, Humpback, Bowhead, Gray, Blue. "Whale" alone is mostly right whale in Maury's books, says the archive. Pilot whales, grampus and killer whales (3,856 days, nearly all Census) are shown apart.
- In the catch charts every day between the first and last catch of a voyage counts as a day at sea.

**Seen so far:** columns, counts, gaps, and the noise with **false** months. No sighting was set against the true moon. In T-1834 and T-2609 the contributor's project saw strike rates by year, not by moon.

## Method

1. **Time.** A ship's day ran from noon to noon and carried the date of its end. Its middle is local midnight at the start of the date: 0 h minus longitude / 15 hours. Days without a longitude take the last one known.
2. **Phase.** Moon minus sun in longitude, Meeus 1998 eq. 48.4, good to a fraction of a degree or so. 0 is new, 180 full. Checked on the new moon of 6 January 2000 and the solar eclipses of 1842 and 1851.
3. **Compare each voyage only with itself.** A voyage-month runs from new moon to new moon on one ship. It is used if at least half of its days are logged and it has at least one encounter. This removes ground, season, crew and year.
4. **Curve.** The rate at phase a is 1 + b1 cos a + b2 sin a + b3 cos 2a + b4 sin 2a, relative to the voyage-month's mean. b = I⁻¹U, U = sum over encounter days of (x minus the mean x of the logged days of that voyage-month), I = sum over days of (rate of the voyage-month) times the squares and products of the same differences. **Swing** = highest minus lowest point of the curve, as a share of the mean rate.
5. **Chance.** 600 false months between 23.7 and 38.9 days run through the same program. Left out are speeds within 0.15 months a year of the true month, and within 0.1 of the calendar month and of the moon's 27.3 and 27.6 day cycles. This keeps runs of good days, gaps, and ships that share a date. V is their covariance about zero, Q = b'V⁻¹b. The p value is the larger of two: chi-square with 4 degrees of freedom, and the share of false months with a Q as large. (The 600 are not 600 independent months; about 100 are.)

## Decision

**Main score**, daily logs first:

1. *Any curve?* p of Q below .05 for sperm whales.
2. *Held out?* The curve of the catch charts points the same way as that of the daily logs: one-sided p below .05 (the projection b_catch'V⁻¹b_daily).
3. *Whales, not crew?* The curve of sperm whales minus that of baleen whales points the same way: one-sided p below .02. (It was .05 at first. The planted moonlit watch then passed as "whales" in 6 to 10% of trials, so it was tightened before any score.)

| Verdict | Rule |
| --- | --- |
| **Yes** | all three |
| **Held, whales or crew unclear** | 1 and 2 |
| **Found, not held** | 1 only |
| **No swing worth counting** | not 1, and the largest difference between any two phases allowed at 95% (Scheffé, all pairs at once) is under 20% of the mean rate |
| **Undecided** | the rest |

**Why 20%.** If two whales, or two ships, each follow the same curve with a swing of 20%, their days coincide 1.005 times as often as by chance (one half of the squared amplitude, 0.1). That is too little to look like company in any test here.

**Second score, the claim of 1959.** Expected sign: more at new and full moon, b3 above 0. Both sets are joined, weighted by their noise. *Supported:* one-sided p below .025 and b3 above 0 in both sets. *Not supported:* the one-sided 95% upper limit is below 0.04 (about 5% more in the weeks around new and full moon than in the others). Else undecided. I have no sign to expect for full against new moon: whalers saw whales by day, and studies disagree. That is why the first step takes any curve.

## Can it see anything, and does it cry wolf?

Synthetic voyages (20 of each kind, with runs, seasons, gaps and shared dates; run while step 3 still stood at .05):

| Planted | Verdicts |
| --- | --- |
| nothing | first step passes in 1 of 20, never "yes" |
| 60% more entries on days 30, 31 and 1 of the calendar month | first step 1 of 20, never "yes" |
| moon, swing 30%, sperm whales only | "yes" 20 of 20 |
| **artefact:** moonlit watch, swing 30%, all whales | "whales or crew unclear" 18, "yes" 2 of 20 |

Real tables with a false month as the moon. For "nothing", each false month is scored against the others. Curves are planted by removing encounters, 200 trials a row, percent:

| Planted | Swing | First step | Yes | Held, unclear | Found, not held | No | Undecided |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| nothing (600 false months) | 0 | 5.3 | 0.5 | 0 | 4.8 | 90.5 | 4.2 |
| most at full moon, sperm whales only | 10% | 68.5 | 30.5 | 0 | 38.0 | 23.5 | 8.0 |
| the same | 15% | 97.0 | 84.5 | 0 | 12.5 | 2.0 | 1.0 |
| the same | 20% | 100 | 99.0 | 0 | 1.0 | 0 | 0 |
| most at new and full moon | 10% | 74.5 | 65.5 | 2.5 | 6.5 | 13.0 | 12.5 |
| the same | 15% | 99.0 | 99.0 | 0 | 0 | 0 | 1.0 |
| a mixed curve | 10% | 54.5 | 31.5 | 0.5 | 22.5 | 24.5 | 21.0 |
| the same | 15% | 89.5 | 82.5 | 1.0 | 6.0 | 3.5 | 7.0 |
| the same | 20% | 99.5 | 99.5 | 0 | 0 | 0 | 0.5 |
| **artefact:** every whale, most at full moon | 20% | 100 | 5.5 | 94.5 | 0 | 0 | 0 |
| the same | 30% | 100 | 3.0 | 97.0 | 0 | 0 | 0 |

So a swing of 15% is found in 90 to 99%, one of 10% in 55 to 75%. A "no" excludes swings of 20% and more, not 10%.

Claim of 1959: with nothing planted it is "supported" in 2.8% of false months and "not supported" in 97%. With b3 = 0.02, 0.03 and 0.04 planted it is supported in 48, 84 and 94%, and wrongly rejected in 52, 16 and 6%. A "not supported" therefore excludes 0.04 and more, not 0.02.

Noise (standard deviation of b1 to b4 over false months): sperm whales in the daily logs 0.014, 0.014, 0.014, 0.013; in the catch charts 0.021, 0.018, 0.016, 0.017.

## What it cannot show

- Sightings by day from the masthead say little about hunting at night. A flat curve would not show that whales ignore the moon, only that meeting them did not depend on it.
- A curve for one sea or season can cancel against another. Only the average over the American grounds is tested.
- A yes would not name the cause: light, tide and squid go with the phase.
- Ships' dates can be off by a day near the date line. This blurs the curve little (planned check: all dates moved by one day either way).
- There is no caller and no listener here.

The mirror in time does not apply: the moon cannot react to whales. False months take its place.

## Planned checks after the score, no part of the verdict

Voyage and lunar month as units for the errors; Maury and Census apart; both halves of the sightings by date; struck whales only; only the first day of a run; pilot whales, grampus and killer whales; dates moved by a day. A second program, `check.py`, with its own reading of the file: eight slices of the time between new moons, the new moons from another formula, blocks of 30 dates, errors by drawing whole voyages. It agrees with the first on the new moons of 1781 to 1923 within 0.5 degrees, about an hour.
