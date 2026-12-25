# Plan · How much does a baboon's grunt tell about the other's next act? A yardstick for calls

@NikitaZhidkov with Claude Code (Opus 5.6) · 24 December 2026 · written before the chacma score

## Question

One female baboon walks up to another. Sometimes she grunts. **How much better can we forecast what the other female does next if we know about the grunt**, for pairs the forecast has never seen, beyond who the two are, their rank, kinship, bond and infants?

We ask for the size, on the score most pages here use: the share of squared error (Brier score) that knowing the call takes off. More than 80 forecasts of a listening whale have failed. Nobody has said what a call that does carry a message would score.

**Then the yardstick.** We draw baboon approaches in the numbers our earlier listener tests had. How many of those tests would have noticed the grunt?

## What is known, and by whom

- **Joan Silk, Robert Seyfarth and Dorothy Cheney** ([2016](https://doi.org/10.1371/journal.pone.0163978), chacma baboons, Botswana): approaches with a grunt lead to more friendly acts and less aggression.
- **Joan Silk, Eila Roberts, Veronika Städele and Shirley Strum** ([2018](https://doi.org/10.1371/journal.pone.0204601), olive baboons, Kenya): the same. The *other* female is friendly more often too, odds x1.59, and aggressive less often, x0.35.
- [Cheney, Seyfarth and Silk 1995](https://doi.org/10.1006/anbe.1995.0237): a lower-ranking female moves away less often if the one who comes grunts.

**So the direction is theirs and is not our finding.** Open are the size on unseen pairs, the other female's own act in chacma baboons, and the yardstick.

Here: [T-2103](../../theories/current/reply-power.md) planted links of a *chosen* size into 20 retired tests. [T-970](../listener-power.md) worked out what 12 listener tests could see and claimed no median. Neither had a real call with a known effect. [T-2750](https://github.com/DenisSergeevitch/whales2human/pull/2750) made a yardstick from movement, not sound. No page here uses baboons.

## Two explanations

| | Unseen pairs | Same two females, same infants, rank and bond, with and without a grunt | Grunt *after* the act |
| --- | --- | --- | --- |
| **The grunt tells what the other will do** | gain | difference | smaller |
| **Grunts are given where peace was likely anyway** | gain | **none** | as large |
| **A friendly mood of the moment moves both** | gain | difference | as large |

The data have no dates, so the third row cannot be excluded by the main test. The mirror speaks to it.

## Data

| | Olive baboons: **build** | Chacma baboons: **test** |
| --- | --- | --- |
| File | `Dryad.xlsx`, [Zenodo 4993169](https://zenodo.org/records/4993169), CC0 | `Dryad data.txt`, [Zenodo 4972664](https://zenodo.org/records/4972664), CC0 |
| SHA-256 | `e4f0af8a…00ae327` (full in the program) | `cd019443…6922978` |
| Rows, as counted by the scout and again by us | 16,830 | 12,273 |
| Used | 16,784 (46 without infant status) | 12,215 (58 where both grunted or the code does not say who) |
| With a grunt of the one who comes | 2,456 | 3,386 |
| Females, directed pairs, pairs | 32, 824, 440 | 64, 1,717, 987 |
| Same situation both with and without | 711 situations, 11,460 rows | 1,025 situations, 4,707 rows, 2,283 grunts |

*Situation* = same caller, same listener, both infant states, who ranks above, and (chacma) the same value of the bond index, which changes from period to period. **39% of the chacma rows are in such a situation, and only these speak to the main rival.**

**Chacma codes.** Each row holds the first and second act after the approach. The digit says who: 1 the one who came, 2 the other. The file does not explain this, so we checked it on rows without any grunt: `DISP_1` has the comer above in rank in 1,630 of 1,654 rows, `SUBM_2` in 183 of 186, `SUBM_1` in 2 of 43.

| Line | Chacma: the very next act is | Olive: the second act is |
| --- | --- | --- |
| **The other does something friendly** (has the vote) | `NICE_2`, `BABY_2` | `act2affil_2`, `act2baby_2` |
| The other gives way or submits (no vote) | `DISP_1`, `SUBM_2`, `SUBMV2` | `act2aggr_1`, which mixes it with aggression by the comer |
| The caller herself does something friendly (no vote) | `NICE_1`, `BABY_1` | `act2affil_1`, `act2baby_1` |

**Next act:** after a grunt (`firstact` = `GRUNT1`) the second act, without one the first act. So each side has one chance. Everything else counts as "no": nothing, leaving, a grunt back, joint acts (`_3`), unclear digits.

The olive table does not name the first act of a silent approach. There "without" means the *second* act, and an approach that ended after one act counts as "no". **On made-up acts with no link this fakes a gain of about +0.6%.** So the olive gain is too large, and the chacma table, read by the next act, is the test. The olive coding sheet swaps two pairs of labels: `timeact1` with `timeact2`, and who handles whose infant. Times and infants in the table show the right order.

## What we have seen

- All published numbers above, and the whole olive table ([output](build.txt)). We chose the ridge penalty on it (30, of 3, 10, 30, 100).
- **Olive result:** friendly act of the other +1.04% (+0.09 to +1.99) of the squared error, +0.36% (−0.48 to +1.15) with the rows of the paper. Caller's own friendly act +8.2%.
- **A hint on the chacma outcome, by our slip.** We counted all acts, then counted them again in rows without a grunt to learn the codes. The difference gives the raw rate after any grunt: about 3% friendly acts of the other, as many as without, and about 6% giving way against some 24%. We have not looked at pairs, infants, ranks or any score. No rule was changed for it.

## Method

1. **Forecast without the call:** ridge logistic regression on infants of both and their product, rank (above, unknown, difference, above with infant), kinship (mother or daughter, sister, other kin), bond index and rate of aggression (log), who comes, who is approached. **With the call:** plus the grunt, alone, by infant and by rank. Penalty 30 on females, 1 on the rest.
2. **Unseen pairs:** ten parts by pair, both directions together. A pair is never trained on. Gain = 1 − squared error with ÷ without, all approaches pooled.
3. **Same pair:** share of the act with less without a grunt inside a situation, weighted by n₁n₀/n. p, two-sided, from 9,999 new deals of the grunts inside the situations.
4. **Ranges:** females drawn again 2,000 times. An approach counts as often as the caller times the listener was drawn.

## Decision, on the friendly act of the other female

| Verdict | When |
| --- | --- |
| **SHOWN** | same pair: p ≤ .025, range off zero, and both again in the approaches where the other did not give way |
| ... **AND LARGE** | whole range of the gain at 1% or more, a line used here before (T-600) |
| ... **BUT UNDER THE LINE** | whole range below 1% |
| ... **SIZE OPEN** | neither |
| **NOT SHOWN** | anything else |

A gain on unseen pairs without a same-pair difference is reported as *context, not call*.

**Yardstick, described and not voted on.** [24 listener tests](noes.csv): the twelve of T-970, taken as they coded them, and every page of `theories/failed/` whose LOG row (main at `1f45ec44f`) asks if another whale's sound foretells a yes/no act of the listener and gives "a/n against b/m". (1) Draw real approaches, none twice, with as many grunts and silent approaches as the test had cases with and without the cue. Pairs come in random order and give both kinds in that ratio until the numbers are reached. A one-sided test inside pairs at .05, 2,000 draws, and beside it the same with the grunts dealt anew inside each pair. This spreads the cases over far more pairs than the 3 to 14 dates or tag pairs of the whale tests, which flatters them again. The test keeps pairs apart but not infants, and that flatters too. (2) Plant the grunt's odds at the whale test's own base rate, cases taken as independent, which flatters the test. We count tests that notice the grunt in 80% of draws. If fewer than half do, we say that most of these noes could not have seen a call like this one.

## Would the test notice, and is it fooled?

Made-up chacma approaches with the real females, pairs, infants and ranks. Each approach is a race between a grunt, a friendly act, giving way, an act of the caller and nothing. ([Output](made-up.txt), [counts](counts.txt))

| 200 made-up tables each | Friendly act: SHOWN | by the chance test alone | Same-pair difference | Gain, 5 tables |
| --- | ---: | ---: | ---: | ---: |
| No link | **0.5%** | 4% | 0.0 points | −0.06% |
| No link, friendly pairs grunt more | **0%** | 0.5% | 0.0 | +0.08% |
| No link, grunts and acts each come in runs | **0%** | 4.5% | +0.1 | −0.03% |
| Trap: giving way comes before a grunt can | **0%** | 55% | +1.8 | +0.12% |
| Trap: a hidden mood of the moment moves both | **46.5%** | 100% | +4.3 | +0.33% |
| Grunt makes friendly acts 1.5 times as quick, giving way 1.5 times as slow | 40.5% | 98.5% | +3.5 | +0.31% |
| twice | **99.5%** | 100% | +6.8 | +1.29% |
| three times | **100%** | 100% | +12.9 | +3.70% |

**What could this study detect?** A grunt that doubles the pace of friendly acts, almost surely. At 1.5 times it is missed in six trials of ten. NOT SHOWN therefore does not exclude a weak link. The range of the gain says what is excluded.

With "gives way" the same trials show a difference in 0% without a link, but in **30%** if acts only come in runs and in **100%** if giving way comes early.

**What this changed before the score.** At first "gives way" had a vote too. The trials took it away. If a female who wants to leave does so at once, there is no time for a grunt, so a grunt also means *she is still here*. That alone fakes a difference with no link at all. **We will not read "gives way" as an effect of the call, whatever it shows.** The friendly line got its second demand for the same reason.

**A hidden mood of the moment fools the main test in about half of the trials.** SHOWN therefore means "the grunt foretells", not "the grunt causes".

## Planned rows without a vote, all reported

- **Mirror in time:** among approaches with two acts, act after the grunt against act before it, each compared with approaches without any grunt. On made-up acts its ranges are about ±10 points, so only a large mirror would show.
- Grunts dealt anew inside situations: what gain is left.
- Neither female seen before (females in five groups, 25 blocks).
- Second act for all approaches, as in the olive table (it fakes a gain, see above). With and without an infant. Comer above and below. Kin and not kin.
- Joint friendly acts counted. A grunt back counted as friendly.
- Gives way: after a grunt against after a friendly act of the caller, where she is still there too. And how many of the silent givings-way would have to go before the difference is gone.

**Rehearsed** on the real situations and grunts with made-up acts. Two faults were found and mended before the score: the mirror first compared unequal slots, and the yardstick drew many approaches from few pairs with repeats, which "found" a link in 20 to 45% of draws where none was.

## What it cannot show

- That the grunt causes anything. That whales have such a call.
- Anything about days: the table has no dates, so approaches of one morning may count as separate.
- Baboons see each other at two metres. A whale test has worse data, so the yardstick flatters whale tests.

## Replay

    python -I experiments/grunt-yardstick/grunt.py INPUTS --check
    python -I experiments/grunt-yardstick/grunt.py INPUTS --build
    python -I experiments/grunt-yardstick/grunt.py INPUTS --made-up 200
    python -I experiments/grunt-yardstick/grunt.py INPUTS --score
    python -I experiments/grunt-yardstick/grunt.py INPUTS --thin experiments/grunt-yardstick/noes.csv

`INPUTS` holds `silk-2018-olive-grunts/Dryad.xlsx` and `silk-2016-chacma-grunts/Dryad data.txt`. Python 3 with numpy.
