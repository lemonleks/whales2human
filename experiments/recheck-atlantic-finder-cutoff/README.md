# The Atlantic echo finder with a cutoff chosen on other dates

T-4607 · [#5251](https://github.com/DenisSergeevitch/whales2human/pull/5251) · @SeiOkami with Codex · 2026-12-31

With a threshold fitted on other UTC date groups, v4 matched **333 of 736** Atlantic reference whale-minutes and v3 matched **236 of 736**. The gain was **13.18 percentage points** (95% date interval **6.19 to 22.24**). The backing rate among adjudicable lines differed by **+0.21 points** (−4.02 to +4.37), leaving a loss larger than the prespecified 3-point allowance compatible with the data. **Joint verdict: inconclusive.** The hit-count advantage survived cross-fitting. The [original result](../../discoveries/version-4.md) at equal support remains open.

| Prespecified comparison | v4 | v3 | v4 minus v3 (points) |
| --- | ---: | ---: | ---: |
| Same-minute match | 333/736 | 236/736 | +13.179 (+6.194 to +22.240) |
| Backing among adjudicable issued lines | 1,003/1,410 | 561/791 | +0.212 (−4.024 to +4.365) |
| After removing the largest date and refitting, same-minute match | 290/649 | 194/649 | +14.792 |
| After removing the largest date and refitting, backing | 956/1,344 | 520/734 | +0.286 |
| No propeller exclusion, cutoff chosen on other dates, same-minute match | 330/739 | 239/739 | +12.314 |
| Pooled clean calibration, same-minute match | 333/736 | 236/736 | +13.179 |

Both finders matched 196 minutes. V4 alone matched 137, v3 alone matched 40, and neither matched 363. The [miss list](misses.csv) gives the row number in the pinned Atlantic minute CSV, counted from 1 with the header, and both hit flags for every case either finder missed. V4 issued 2,178 lines and v3 issued 1,078. The judge could not assess 768 v4 lines and 287 v3 lines. Those lines have no backing label and can still match a reference minute.

## Scope and sensitivity

The [frozen plan](plan.md) used the Atlantic voting deployments in [#4607](https://github.com/DenisSergeevitch/whales2human/pull/4607). The first implementation stopped at its planned guard on the manifest entry BLE2019-705_20200707T235958Z, which starts two seconds before midnight and continues into the next date. Before any outcome was evaluated, [the dated change](methods-note.md) grouped the UTC dates touched by such a recording. The manifest joins April 25 with April 26 in 2019 and July 7 with July 8 in 2020. This grouping applies to cutoff fits, all held evaluations, uncertainty draws and deletion of the largest group, 16 June 2019.

[#5228](https://github.com/DenisSergeevitch/whales2human/pull/5228) identified propeller tracks. Our screen dropped six manifest recordings, five with lines or eligible minutes. Those files contained 745 candidate lines and three eligible reference minutes. The two documented missed propellers were outside the test list. The screened score used 115 recordings in 108 UTC groups, with reference minutes in 49 groups. Every fold found a cutoff. The primary intervals resample the held results by date group with the fitted cutoff for each group fixed. Their validity for a newly calibrated sample and for recurring whales across dates is open.

The four microphones support a line by its arrival direction or its match to their recorded tracks. This agreement is a proxy for correct attribution and can admit non-whale sources. The excluded recordings may also contain whales, and unflagged recordings can contain other machine sounds. The comparisons reuse the Atlantic test tables and address a threshold selection decision on those inputs. An independent Atlantic evaluation would freeze the single cutoff before any new data are opened and use four-microphone or independently annotated reference labels, including the uncertain cases.

## Replay and verification

Run from the repository root with Git and Python 3. The programs read the compressed bytes pinned in [the plan](plan.md#inputs-credit-and-replay) directly from Git. They require no downloaded sound. The second program uses a trial of every attainable cutoff with exact rational shares and scores each reference row by the best matching line per finder. Its counts agree for all primary hits, misses, issued lines, backing labels and cutoff abstentions.

```sh
python -I -B experiments/recheck-atlantic-finder-cutoff/check.py --self-test
python -I -B experiments/recheck-atlantic-finder-cutoff/check.py
python -I -B experiments/recheck-atlantic-finder-cutoff/verify.py
```

Expect `Screened date-held: 333/736 v4 vs 236/736 v3; gain +13.179 pp`, `Verdict: INCONCLUSIVE`, and `Independent minutes: 333/736 v4 vs 236/736 v3`. Add `--dates --misses` to the scorer command for the held-cutoff fits and minute-level audit trail. The experiment uses @Tenischev's T-4607 outputs, @abarsegov's array methods and @lemonleks' whale and beat screens on University of New Hampshire and JASCO Applied Sciences recordings archived by NOAA NCEI. [Archive credits and exact use](../../SOURCES.md#use-log).
