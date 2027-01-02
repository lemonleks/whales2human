# Do recent changes in named peers improve forecasts of a whale's coda forms?

T-4531 follow-up · @SeiOkami with Codex · 2026-12-31 · [#5378](https://github.com/DenisSergeevitch/whales2human/pull/5378) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/cff9c54096896b2cc656e6e6157b853a137b0be8/experiments/recheck-named-peer-form-change/plan.md)

**The named-peer forecast missed the benchmark.** On 38 focal caller-dates across 22 reused dates, following specific peers' most recently recorded repertoire gave 1.614863 nats of loss against 1.614016 when the same peers' older repertoire was updated by a shared unit change. The focal whale's own recent and older repertoire gave the smallest loss, 1.605167. These are predictions of coda rhythm labels conditional on the focal whale being recorded and credited that day.

## Same records, different forecasts

At the beginning of a target date, the models know the focal caller's own most recent and older type profiles. The two peer forecasts also know the same named peers, give higher weights to those previously catalogued with the focal, and differ in how they apply recent changes. The third peer forecast reassigns each recent change to another member of the same peer roster. Target-day forms are used only to measure prediction loss and verify the target's unit. Earlier [#4647](https://github.com/DenisSergeevitch/whales2human/pull/4647) used pooled peer histories. A peer's most recent sample was a median 323 days old, versus 20 for the focal whale. Here recent means the last available date.

| Forecast | Equal-date loss, nats | 95% year-resampling interval for loss | Named gain over this forecast | 95% interval for gain | Dates without gain (of 22) | Cases without gain (of 38) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Named peer changes | 1.614863 | [1.092183, 1.940827] | | | | |
| Shared unit change | 1.614016 | [1.094466, 1.939989] | −0.000847 | [−0.003686, +0.003975] | 13 | 22 |
| Reassigned peer changes | 1.633701 | [1.139652, 1.970646] | +0.018838 | [−0.008981, +0.045534] | 9 | 13 |
| Focal history only | 1.605167 | [1.020026, 2.010265] | −0.009696 | [−0.123999, +0.105991] | 14 | 25 |

The 38 cases span 11 focal IDs, 13 peer IDs, 164 peer slots, four years and three units. There were 81 distinct focal-date labels, nine unseen in that case's prior vocabulary. All 38 named forecasts differed from the shared change and at least one shifted forecast. Of 8,719 rows, 1,500 passed screening. Exclusions were 3,789 by key window or uniqueness, 3,311 by ID, 107 by label, eight by gap validation and four exact duplicate rows. Linked-row, date and count screens removed zero. Of 99 focal-dates, 52 lacked three earlier dates, two lacked enough peers, four lacked repeated co-cataloguing and three had equal peer weights. None failed the stable or agreeing unit checks.

The largest date contributed four focal-dates. Omitting it gave a gain of −0.000608 nats against shared change. Omitting 2010, the largest year with 20 cases, changed that gain to +0.001463. Omitting unit F, the largest with 29 cases, gave +0.001669. The gain against reassignment stayed positive under every omission, but its year interval crossed zero. Against the shared-change rule the strongest adverse date had a gain of −0.031813 and the strongest favorable date had +0.046678, each on one case. [Date means, miss counts, intervals and omissions](result.json) retain the full comparisons.

The small contrast applies to these four reused years and repeated callers. Co-cataloguing can reflect which recordings were sampled. The study leaves direct exposure and shared activity unresolved. A timed follow-up would need independently localized recurring callers, known observation windows and comparable activity.

## Reproduce

[Inputs and screening](plan.md) specify the exact Sharma et al. S01 catalogue, the contributions of Project CETI, Gero and the Dominica Sperm Whale Project, and the pinned T-3074 duplicate map. Only original code and aggregate outcomes are included. Keep the source outside the repository and run from the repository root with Python 3:

```sh
python -I -B experiments/recheck-named-peer-form-change/score.py ../private/DominicaCodas.csv
python -I -B experiments/recheck-named-peer-form-change/check.py ../private/DominicaCodas.csv
```

Expect `"verdict": "MISSES_BENCHMARK"` and `CHECK PASS | 38 focal-dates, 22 dates | MISSES_BENCHMARK`. The checker reconstructs the dataset chronologically, independently computes the probability vectors as keyed rational distributions, and verifies scores, intervals and omissions. The scorer tests differing updates, equal forecasts and the prediction cutoff on synthetic records before it reads the catalogue. Its optional `--audit` writes case locators, forecast vectors and coverage refusals to a private path.
