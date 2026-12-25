# Plan: do errors of the satellite positions make, hide or shrink three results on companions?

Written on 24 December 2026, before any real table was scored with added error. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov.

## Question

Three pages of this project sort tagged sperm whales by their distance: [T-2418](../../theories/current/lost-and-found.md) (together within 16 km, lost beyond 40 km), [T-2496](../../theories/current/passing-strangers.md) and [T-2551](../../theories/current/next-collection.md) (near within 20 km). None of them measured how far off the positions are.

The alarm came from another file. In the public NOAA DIVER table of 2011 some whales wore two tags, and the two places given for **one whale on one date** lie a median 27 km apart. If the tables of the three pages were as rough, a whale could "lose" itself.

**Are the positions those pages really used rough enough to create or to hide their results?**

## Closest results

- [Irvine, Winsor, Follett, Mate and Palacios (2020)](https://doi.org/10.1186/s40317-020-00207-x) measured the error of the satellite positions of 2011 and 2013 against GPS on the same whales. 68% of the best class were within 1.0 km and 68% of the worst (B) within 10.6 km. We use their open data. What they did not ask: what it does to distances between two whales.
- [T-2551](../next-collection/attack.txt) gave five seasons errors as large as off the Azores, and its agreement fell. It assumed 3 km for the other satellite positions and did not measure it.
- [T-2418](../lost-and-found/plan.md) tried made-up errors of 50 km on 5 and 15% of positions. It did not know the real share.
- [T-2496](../passing-strangers/plan.md) assumed 2 and 3 km.
- In LOG.md, SOURCES.md, the theories, and pull requests found by "Argos", "DIVER" and "position error" nobody has measured these errors or used the DIVER file.

## Two explanations and what separates them

| If the result is | another dose of the same error makes it |
| --- | --- |
| made by error | grow |
| real, and blurred by error | shrink |

The method is known as simulation and extrapolation ([Cook and Stefanski 1994](https://doi.org/10.1080/01621459.1994.10476871)). It needs a measured error. Hence part 1.

## Data

The files of T-2551, pinned there by SHA-256 ([program](../next-collection/nextsea.py)): Gulf of Mexico 2002 to 2005 (51 whales), 2011 and 2013 (17), Gulf of California 2007 and 2008 (26, GPS only), Bahamas, Azores. T-2418 and T-2496 use the first two. DIVER: SHA-256 `37db040c37c429f86de2f263db6386375784fa5b34d87733f94968df5d4f2e77`, used in part 1 only.

**All these whales were scored before.** This is a check of three known results, not new evidence on whales. I know the three published numbers. I had not seen what more error does to them.

## Part 1: the error, measured before this plan

[Program](measure.py), [output](measured.txt). No two whales are compared, except their errors in the fourth row. The table is a result already, not a forecast.

| | Found |
| --- | --- |
| Satellite positions the pages use (Argos classes 0 to 3), against GPS on the same whale at the same time, 2011 and 2013 | off by a median of 3.0 km, 95% within 11.2 km, 1.9% over 16 km (979 positions, tag with archive). 1.1 km, 95% within 14.4 km, none over 16 km (35 positions, the ST15 tag that was also used in 2002 to 2005) |
| **One whale seen by two tags**, treated by the programs as two whales | five whales, 86 days: **4.8 km apart**, 9% over 16 km, one day over 40 km. **No false loss.** Its movement agrees with itself at +0.95 |
| Do errors last? | under 2 hours a little (+0.17 to +0.30), after that not (-0.07 to +0.02) |
| Do two whales share an error when one satellite places both? | no: +0.01 (-0.20 to +0.19), 269 pairs |
| DIVER, one whale and two tags known from the Movebank archive too | 23 km apart, 68% over 16 km. The nearer place is 6 to 8 km from the GPS track, the farther 20 to 31 km |

GPS means 5 satellites or more, on a line between two fixes at most an hour apart, or the nearest fix within 20 minutes.

**Drawing an error.** A position gets an error drawn from the measured ones of its own class. For 2002 to 2005 no class is given. The [report](https://espis.boem.gov/final%20reports/4444.pdf) (page 104) says that half of the kept positions were of class 1 or better, so half draw from classes 1 to 3 (errors over 100 km left out, because the team filtered by speed) and half from class 0. This is rather too much, since the filter took out bad ones of class 0 too. A GPS position gets half the time the jump, beyond swimming at 6 km/h, of a random pair of fixes less than 20 minutes apart with that number of satellites, in a random direction. Off the Azores the model's own error is drawn, on each axis. Off the Bahamas the classes of the Gulf of Mexico are used, although those tags sat on the fin.

## Part 2: made-up whales with known company, run before this plan

[Program](dose.py), [output](test.txt). The programs of the three pages are loaded unchanged. The made-up whales report at the real times of the real whales. The page is scored on their exact positions, and again after every position got one error. For T-2418 the made-up whales are those of its own program. For the other two they go in groups of five that pass each other by accident, at 28 km a day on each axis. These numbers were chosen so that the seen agreement resembles the published one.

**T-2418**, 60 archives each. The number is the ratio of meetings to accident.

| Made-up whales | True | Seen with error | Effect of the error, mean (90% of archives) | Right word without / with error |
| --- | ---: | ---: | ---: | --- |
| **Lost whales meet by accident only** | 1.07 | 1.03 | **-0.05** (-0.47 to +0.42) | "no" 70% / 83%, a false "yes" never / never |
| **On 1 day in 20 a lost whale turns back to its group** | 2.07 | 2.05 | **-0.02** (-0.58 to +0.78) | "yes" 28% / 27% |
| Groups never part, every loss is an error | 0.81 | 0.74 | -0.06 (-0.60 to +0.63) | false "yes" 2% / 0% |
| *Artefact:* the same, and 5% of positions 50 km off | 0.86 | 2.09 | +1.23 (+0.06 to +3.19) | false "yes" 0% / 3%, "only short losses" 8% / 33% |
| *Artefact:* accident only, errors last three days | 1.02 | 1.08 | +0.06 (-0.36 to +0.49) | a false "yes" never / never |

**T-2496**, 40 archives each. The number is the agreement of movement, -1 to 1.

| Made-up whales | Strangers, true, seen | Companions, true, seen | Surplus of companions, true, seen | Right word without / with error |
| --- | ---: | ---: | ---: | --- |
| No link at all | +0.01, +0.03 | +0.02, +0.04 | 0.00, +0.01 | "nothing to explain" 100% / 98% |
| Company only | 0.00, +0.02 | +0.98, +0.89 | +0.99, +0.87 | "company" 100% / 98% |
| Place only | +0.69, +0.62 | +0.69, +0.65 | 0.00, +0.02 | "place" 95% / 92% |
| **Company and place** | +0.57, +0.49 (**-0.07**) | +0.97, +0.89 | +0.41, +0.39 (**-0.02**) | undecided 52% / 58% |
| *Artefact:* no link, all whales share an error of 8 km each hour | +0.04, +0.43 | +0.02, +0.39 | -0.02, -0.04 | "nothing to explain" 100% / 22%, false "place" 62% |

**T-2551**, 40 archives each. The number is the average of the seasons outside the Gulf of Mexico.

| Made-up whales | True | Seen | Effect (90% of archives) | "General" without / with error |
| --- | ---: | ---: | ---: | --- |
| No link at all | -0.02 | -0.01 | +0.01 (-0.09 to +0.10) | 0% / 0% |
| **Near whales move alike, strongly** | +0.96 | +0.84 | **-0.13** (-0.17 to -0.08) | 88% / 100% |
| **Near whales move alike, less** | +0.88 | +0.76 | **-0.12** (-0.16 to -0.08) | 92% / 95% |
| *Artefact:* no link, all whales share an error of 8 km each hour | -0.01 | +0.24 | +0.24 (+0.09 to +0.42) | 0% / 0% |

Two things show already. The measured error does not make company or meetings on average, it blurs them. And for T-2418 it still moves a **single** table's ratio by up to half a unit either way, by luck.

## Part 3: the score

Every position of the real tables gets one, two or three further errors, 100 tables each. The page's program scores each.

- **a** = mean effect of the error in the made-up worlds that resemble the page (bold rows above): T-2418 -0.03, T-2496 strangers -0.07 and surplus -0.02, T-2551 -0.12.
- **b** = change of the real result by one more dose, mean of 100 tables. **Not known when this is written.**
- **Limit**, a change that would matter: 0.15 for the ratio to chance of T-2418 (4 of its 38 meetings), 0.10 for the agreement of strangers and the surplus of companions in T-2496 (their ranges are twice as wide and more), 0.05 for the average of T-2551.

| Verdict | Rule |
| --- | --- |
| **The number stands** | a and b both within the limit |
| **Inflated by error** | not so, and a and b both above 0 |
| **Weakened by error** | not so, and a and b both below 0 |
| **Cannot tell** | anything else |

And for the page's own word ("undecided" on all three): **firm** if at least 80 of 100 tables with one more dose give the same word, else **shaky**.

**By how much?** The values at 0, 1, 2 and 3 more doses are carried back to "minus one dose", which is no error at all, on a least-squares line. For agreement the line goes through 1 / agreement, because independent error adds the same to the squared movements with each dose. In the made-up worlds this still falls short by about 0.03 for strangers and 0.06 for the average of T-2551. So it is given as "at least", never as an exact size.

A value above 1 is read as 1.

The whole score was rehearsed on made-up whales with three tables per dose (`dose.py rehearse`). It has not been run on a real table.

**Planned variant, does not decide:** errors that stay the same for a whole day.

## What is known beforehand, and what can fail

- The effect a is known. If b goes the other way, or passes the limit while a does not, the verdict changes.
- **A result made by error that we did not measure would escape.** The planted artefacts show it: errors of 50 km on 5% of positions would double the ratio of T-2418, and one more dose of the measured error would raise it by only 0.23 (-0.61 to +1.08). An error shared by all whales would give an agreement of about +0.2 to +0.4 out of nothing, and one more dose would not make it grow. That is why part 1 measures the share of wild positions and the shared error.
- The false-alarm rate of the pages' own rules with and without error is in the table (rows "no link" and "by accident").
- A mirror in time does not apply: no event is said to follow another here.

## What this cannot show

- Nothing about whales listening. No sound is involved.
- Whether tagged neighbours are companions. Only whether the distances are good enough to ask.
- The error of 2002 to 2005 is taken from the same kind of tag in 2011, not measured on those whales.

## Commands

```sh
python3 -I experiments/tag-error/measure.py . INPUTS DIVER.csv   # part 1
python3 -I experiments/tag-error/dose.py test  . INPUTS 40       # part 2, T-2418 was run with 60 (last argument: name of one page)
python3 -I experiments/tag-error/dose.py score . INPUTS          # part 3
```

## Added on 25 December 2026, after the score and the review

Everything above is as it was before the score. Three things in it are wrong or incomplete. The [page](../../theories/current/tag-error.md) has the corrected result.

- **"Drawing an error":** the report does not say that the kept positions of 2002 to 2005 below class 1 were of class 0. It puts 0, A, B, Z and X into one group. [mixed.py](mixed.py) repeats the rule with 0, A and B in the shares of the ST15 tags of 2011 and class B errors of those tags. Then T-2418 comes out as "cannot tell" and the strangers of T-2496 as "weakened by error".
- **"The same kind of tag in 2011":** the errors drawn for 2002 to 2005 come to 96 to 97% from the other tag, the Mk10.
- **"The nearer place is 6 to 8 km from the GPS track, the farther 20 to 31 km":** sorting any two distances gives such a table. It does not show that one tag is better.
