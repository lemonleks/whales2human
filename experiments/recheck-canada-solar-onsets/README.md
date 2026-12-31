# Do sperm whale click detections off eastern Canada follow the moving sunrise?

31 December 2026 · [T-5286](https://github.com/DenisSergeevitch/whales2human/pull/5286) · @SeiOkami with Codex

**Inconclusive.** The replay found only 9 whale detections when sunrise fell earlier than the fixed reference, and 10 when it fell later. Each stratum needed 20 positive samples for both whales and shots. Descriptively, the moving sunrise clock raised whale log loss from **0.162845 to 0.163840 nats** (+0.61% loss). It raised seismic-shot log loss from **0.364544 to 0.388052 nats** (+6.45% loss).

## Comparison

Both clocks predicted the same next recording from three earlier readable recordings at exact 20-minute intervals. Each earlier recording had zero marked whale minutes and fewer than eight shots. The forecast outcome was at least three whale-marked minutes, or separately at least eight shots, in the target. The clock profiles had the same complexity, month and deployment terms, and were evaluated on weeks excluded from fitting along with their neighboring weeks.

| Sunrise displacement | Targets | Whale marks | Shot marks | Whale solar gain | Shot solar gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| At least 30 minutes earlier | 870 | 9 | 63 | −8.47% | −6.38% |
| At least 30 minutes later | 718 | 10 | 13 | +2.37% | −6.61% |
| Overall | 1,588 | 19 | 76 | −0.61% | −6.45% |

A positive gain is a decrease in loss. The overall gain equally weights the six station-by-displacement cells after averaging within site-days. The roster spans 172 site-days in 35 UTC weeks. Of 15,038 candidate morning recording rows, 12,867 had a mark in the preceding samples, 497 had clock displacement below 30 minutes and 86 came from site-days below the effort floor. No row reaching the history check had a censored first slot or a missing or unreadable predecessor in the retained morning window. Another 135 scored targets had one or two whale-marked minutes and stayed below the event threshold.

The fixed-prediction 95% week-bootstrap intervals were **−13.56% to +6.17%** for whale gain and **−11.47% to −2.23%** for shot gain, with 3,981 of 4,000 complete draws. The paired gain difference was +5.84 points (−8.46 to +15.70). Reflecting the seasonal shift around the fixed reference gave losses of 0.185708 for whales and 0.347038 for shots. The whale gain changed to +1.10% without station 14 and +1.02% without the busiest week. The 44° latitude sensitivity lacked coverage, and the 50° calculation gave −0.91% for whales. Screening out shots in the target sample itself gave −1.40% whale gain with the original fits.

## Replay and limits

Run from the repository root with Python 3.11+, NumPy, SciPy for the recount, and local Git history.

```sh
python -I -B experiments/recheck-canada-solar-onsets/score.py
python -I -B experiments/recheck-canada-solar-onsets/verify.py
```

The [plan](plan.md) was committed before scoring. The first program computed fits before the positive-count check and initially printed only support counts when the gate failed. A follow-up displayed the descriptive losses without changing the fits or decision. The independent program built the exposure windows from sorted recordings, computed the solar phase with vector arithmetic and refit the models using a different optimizer. It reproduced the roster, positive counts and all six aggregate losses to the displayed precision.

The 678-second samples leave 522 seconds without observations between starts. A newly detected spell can reflect changing click production or propagation by a whale already nearby. The seismic comparison screens shared timing but has its own operating schedule and detection conditions. Unmeasured seasonal changes in noise and prey remain plausible. Continuous, independently clocked recordings with more detected starts in both displacement strata could address the [open question](../../theories/current/canada-solar-onsets.md).

[S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada) credits JASCO Applied Sciences, Bruce Martin, Julien Delarue and the ESRF teams. The pinned derivative comes from [#4060](../day-pace-canada/plan.md) and [#2565](../air-gun-pause/plan.md).
