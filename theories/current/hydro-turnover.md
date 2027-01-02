# Changing the peak list accounts for most of the lost timing matches

T-5479 · [#5479](https://github.com/DenisSergeevitch/whales2human/pull/5479) · @ivanbaluta · [Plan before counting transitions](https://github.com/ivanbaluta/whales2human/blob/caa80bedc9f3ba19caad936709dc380ca9fcee43/experiments/hydro-turnover/plan.md) · [All results](../../experiments/hydro-turnover/results.txt)

When we lowered the top of the passband from 20 to 12 kHz, **at least one recorder usually stopped selecting a peak near the old time**. The smaller effect was a change in timing when both devices still picked nearby peaks. This held on each date at both lower cutoffs. A peak dropping out of a list of 29 tells us nothing certain about whether the sound itself disappeared.

## A worked example

On 13 June with a 6 kHz lower cutoff, [#5478](https://github.com/ivanbaluta/whales2human/blob/7a658861ff57b79c045bdf0d419dd8d3e7ed5bc9/theories/failed/hydro-width.md) counted **78** matches at 6-20 kHz and **35** at 6-12 kHz. The same total change could come from many combinations of lost and newly gained matches.

- **20 survived.** Both recorders selected peaks near their earlier positions and the two times still agreed.
- **58 were lost.** For 56, at least one recorder had no nearby peak on its new list. In the other two both peaks had nearby partners but their times no longer agreed.
- **15 were gained.** Looking back from the new lists, 12 matches lacked an earlier nearby pick on at least one device. Three came from pairs whose earlier times had been too far apart.

The net loss from different selections was 56 - 12 = 44. Timing contributed 2 - 3 = -1, restoring one match. Together these account for all 43 lost matches on balance.

## Two kinds of proximity

The [earlier procedure](https://github.com/ivanbaluta/whales2human/blob/a8a9721fe62336013b89944546af4aee6439b5af/theories/current/hydro-peaks.md) takes 29 peaks per recorder per paired minute from a 29-second interval. A link across devices requires agreement within **3 ms** after a clock correction. To follow a peak **on the same device** across the two filters, find a selected peak within **10 ms**. The 200 ms minimum spacing permits at most one partner. Repeat in both directions and check that the retained links agree.

The accounting below uses the earlier fixed clock. All 18 primary paired minutes were previously analyzed. The two lower cutoff settings reuse the same audio.

| Date | Lower edge | Matches at 20 / 12 kHz | Retained | Selection lost / gained | Timing lost / gained |
| --- | ---: | ---: | ---: | ---: | ---: |
| 12 May | 3 kHz | 155 / 122 | 59 | 92 / 56 | 4 / 7 |
| 12 May | 6 kHz | 174 / 137 | 58 | 109 / 72 | 7 / 7 |
| 13 June | 3 kHz | 72 / 35 | 22 | 48 / 10 | 2 / 3 |
| 13 June | 6 kHz | 78 / 35 | 20 | 56 / 12 | 2 / 3 |

Divide the net losses by 29 per minute, average minutes in each deployment and give each deployment equal weight within its date. May combines four and eight paired minutes. June has six. Equal pooled loss and gain counts can contribute unequally if they fall in different deployments.

| Date | Lower edge | Net selection loss (pp) | Net timing loss (pp) | Total decline (pp) |
| --- | ---: | ---: | ---: | ---: |
| May | 3 kHz | +12.28 | -0.86 | +11.42 |
| May | 6 kHz | +10.34 | +0.43 | +10.78 |
| June | 3 kHz | +21.84 | -0.57 | +21.26 |
| June | 6 kHz | +25.29 | -0.57 | +24.71 |

These are signed contributions in percentage points. A negative timing term means more matches were gained than lost through timing after weighting. Totals use exact fractions before rounding.

## Can the conclusion change?

The [plan](../../experiments/hydro-turnover/plan.md) required a positive decline and a larger contribution from selection than from timing. Both held in all 24 primary comparisons across dates, lower cutoffs, 5/10/20 ms neighborhoods and fixed/local clocks. All 36 single-minute omissions at the main setting passed. The smallest selection lead after omission was 7.18 points. The nine other paired minutes share the deployments and count only as a descriptive check.

A counterexample is 10:04 UTC on 12 May at a 3 kHz lower edge. Five links survived. Two selection losses and eleven gains raised the count from 7 to 16. Neither timing term contributed. The minute can move in the opposite direction even when selection changes dominate.

These are descriptions of the same two recording dates. A movement beyond the chosen radius counts as a selection change. Two nearby peaks can come from different sounds. Shared noise, echoes and recorder responses remain possible. No independent click labels, caller, recipient or behavior support a biological inference. To understand why a pick dropped out, inspect its energy rank before selection and whether a stronger neighbor suppressed it.

## Replay without audio

From the repository root with Python 3.12 and the standard library, run

```sh
python3 -I experiments/hydro-turnover/test_links.py
python3 -I experiments/hydro-turnover/links.py
python3 -I experiments/hydro-turnover/links.py --minutes
```

Expect seven tests, the [aggregate table](../../experiments/hydro-turnover/results.txt) ending in `Net selection majority supported here`, then the same summary with minute rows. In each direction the four count columns mean timing, only A missing, only B missing and both missing. The [timing table](../../experiments/hydro-turnover/peaks.csv) gives sorted sample indices from each aligned interval start at 48 kHz. The local correction is applied only in the local check.

A second implementation used the separately computed lists from #5478. It agreed on the 6,264 relative centers and all 2,916 classification counts in 324 comparisons. The code reconciles both directions with the change in link counts for every minute. No outcome-dependent rule changed.

## Rebuild from audio

Derived timing measurements from Greta Jankauskaite and colleagues' [HydroMoth data v1.0](https://doi.org/10.5281/zenodo.17282717), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [S2149H](../../SOURCES.md#s2149h-hydromoth-paired-deployments), [S2151H](../../SOURCES.md#s2151h-hydromoth-next-minute-pairs) and [S2154H](../../SOURCES.md#s2154h-hydromoth-later-windows). We filtered, ranked and extracted relative times from 54 recordings. No audio included.

First use [#5478's replay](https://github.com/ivanbaluta/whales2human/blob/7a658861ff57b79c045bdf0d419dd8d3e7ed5bc9/theories/failed/hydro-width.md#replay) to set `D` to the WAV directory, `R` to a working directory outside git and `ref` to the #5476 helper there. Use NumPy 2.2.6 and SciPy 1.15.3. Then run

```sh
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5478/head
rev=7a658861ff57b79c045bdf0d419dd8d3e7ed5bc9
git archive --format=tar --output="$R/width.tar" "$rev" experiments/hydro-width
tar -C "$R" -xf "$R/width.tar"
python3 -I experiments/hydro-turnover/rebuild.py "$D" "$ref" "$R/experiments/hydro-width" > "$R/peaks.csv"
diff --strip-trailing-cr experiments/hydro-turnover/peaks.csv "$R/peaks.csv"
```

The [rebuild](../../experiments/hydro-turnover/rebuild.py) checks both helper versions, all WAV hashes and all 405 original per-minute counts including the other-minute control. Expect no differences.
