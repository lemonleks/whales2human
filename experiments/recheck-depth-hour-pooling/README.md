# T-4486 · Pooling companion and hour depths

@SeiOkami with OpenAI Codex · [#5165](https://github.com/DenisSergeevitch/whales2human/pull/5165) · [Frozen plan](plan.md)

On the same 1,551 forecasts as [#4486](../../theories/current/depth-companion-hour.md), a randomly chosen companion saved **15.49%** of squared depth error after distance adjustment, while a randomly chosen earlier track saved **11.05%**. When both sides pooled all their donors and refitted their slopes, the companion saved **18.67%** and the hour **22.82%**. The pooled gap was **−4.16 percentage points** (95% interval −14.16 to +4.80). The ordering remains unresolved.

## What changed

A random draw pays for the variation between eligible donors. Averaging the inputs while retaining the old slopes improved both arms by similar amounts. The hour gained most when its pooled forecast was refitted on the 2018–2019 season. Its slope rose from 0.249 to 0.512. The companion slope rose from 0.447 to 0.509.

| Forecast on the same cases | Adjusted companion saving | Adjusted hour saving | Adjusted gap, pp | Raw gap, pp |
| --- | ---: | ---: | ---: | ---: |
| Expected loss of one donor | 15.494% | 11.046% | +4.448 | +7.006 |
| Mean donor depth, original slope | 19.233% | 14.832% | +4.401 | +6.915 |
| Mean donor depth, refitted slope | 18.665% | 22.823% | −4.158 | −1.330 |

The removal of within-forecast donor variance accounts for −0.047 pp of the adjusted gap shift. Refitting accounts for a further −8.559 pp. The same direction held after dropping the largest UTC block, which combined 644 forecasts on dates connected to 9 September 2018. The remaining gap was −5.958 pp. The raw pooled gap was −1.330 pp (−9.360 to +7.640). Both intervals draw 22 blocks of UTC dates linked by donor or target windows.

The adjusted pooled companion had smaller loss on 858 individual forecasts and the hour on 693. The hour's largest gain came on 10 September 2018 at 13:09:34 UTC, local track 0, minute 8 in AMAR508, when the absolute error fell from 554 m to 273 m. On 30 April 2018 at 01:43:31 UTC in AMAR501, local track 1, minute 2, the companion had the largest gain, with an error of 164 m against 414 m from the hour. These locators use file start and zero-based minute.

## Coverage and limits

The fit reused 698 forecasts in 96 recordings on 18 recorder dates. Evaluation reused 1,551 forecasts in 138 recordings on 26 recorder dates at Blake Escarpment. Of 3,293 evaluation opportunities with both sources and B's prior depth, 1,742 had no measured target and were left unscored. Another 1,968 had no qualifying companion, 142 had no hour donor, and 1,161 had neither. A further 139 local tracks lacked the usual-depth baseline.

No earlier-donor minute or usual-depth minute for B ended after nominal issue in these inputs. Restricting the 15° bearings to the last two eligible minutes changed the companion membership in 118 of 1,551 forecasts. The nominal score retains the whole-track memberships and smoothed depth estimates for comparability. No independently identified recipient or cue arrival is available. This comparison estimates the value of two ways of aggregating the archived depths. It leaves shared prey conditions, common array error and B's own behavior as alternatives. All forecast dates had prior uses.

The next test is to freeze the pooled rule on a new array and score it with independent B depth, tracks assigned using only past clicks, and B's own recent movement in both forecasts.

## Replay

From the repository root with Python 3.10 or later. The main calculation uses the standard library. The independent matrix implementation uses NumPy, checked with 1.26.4.

```text
python -I experiments/recheck-depth-hour-pooling/score.py
python -I experiments/recheck-depth-hour-pooling/check.py
```

[Scorer output](score.txt) includes per-date losses, donor counts and exclusions. Add `--details PATH` to regenerate case-level losses and exclusions privately. [Independent output](check.txt) matches both cohort fingerprints, all donor memberships, the paired loss gaps and the variance identity. Both tools verify the three compressed input hashes. The first scorer invocation stopped on the UTC suffix in file names before producing any result. The parser fix was committed before the successful run.

[S2576](../../SOURCES.md#s2576-adeon-minute-tables) by @abarsegov, from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) by University of New Hampshire, JASCO Applied Sciences and the ADEON team via NOAA NCEI. [#4486](https://github.com/DenisSergeevitch/whales2human/pull/4486) by @cheack supplies the matched opportunity rules. [#5140](https://github.com/DenisSergeevitch/whales2human/pull/5140) and [#5065](https://github.com/DenisSergeevitch/whales2human/pull/5065) examine timing. No audio or input tables are redistributed.
