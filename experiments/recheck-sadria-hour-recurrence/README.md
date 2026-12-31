# T-5269 · Does beaked-whale detection explain next-hour sperm-whale recurrence?

@SeiOkami with OpenAI Codex · [#5269](https://github.com/DenisSergeevitch/whales2human/pull/5269) · exploratory reuse · [immutable plan](https://github.com/SeiOkami/whales2human/blob/36bcb9147e846c7ff1150dec806f6e2367256be1/experiments/recheck-sadria-hour-recurrence/plan.md) · [open question](../../theories/current/adriatic-hour-recurrence.md)

**Both comparisons were inconclusive under the frozen support rule.** In 1,776 verified forecast hours, 65 had a sperm-whale detection. Only four deployment-weeks had both outcome levels, two in each deployment. The plan required six mixed weeks, with at least two in each deployment.

The target's preceding hour decreased Brier loss after accounting for the preceding beaked-whale detection by 0.008196, with the same sign after dropping each week. Adding the beaked feature to the model with sperm-whale history changed loss by only +0.000064 and the gain changed sign after dropping 24 June 2019. The comparison with the same clock hour one day earlier changed loss by −0.000039. This is evidence about these observed forecasts and their support. Independent recorder effort and true species persistence remain unresolved.

| Main contrast | Hours | Sperm-positive | Brier gain | Conditional 95% interval | Drop dominant week |
| --- | ---: | ---: | ---: | ---: | ---: |
| Own history over common inputs | 1,776 | 65 | +0.008410 | +0.004147 to +0.013404 | +0.007637 |
| Own history after beaked history | 1,776 | 65 | +0.008196 | +0.004109 to +0.012735 | +0.007411 |
| Beaked history after own history | 1,776 | 65 | +0.000064 | −0.000171 to +0.000366 | −0.000013 |
| Attenuation of own-history gain | 1,776 | 65 | +0.000214 | −0.000685 to +0.001362 | +0.000226 |
| Actual beaked history versus prior-day displaced history | 850 | 29 | −0.000039 | −0.000425 to +0.000286 | +0.000110 |

Positive Brier gain means lower loss. Each of 55 contributing weeks gets one vote per primary contrast. In deployment 01, own-history gain after the beaked feature was +0.001386, compared with +0.014762 in deployment 02. These are fixed-fit week intervals, and the support shortfall takes precedence. The reciprocal control, beaked-whale history forecasting its own species, gained +0.009122 (0.004580 to 0.014057), with 162 positive hours and 38 mixed weeks. This checks detectability of a history signal in the table.

| Coverage rule | Verified hours | Sperm-positive | Mixed weeks (01 + 02) | Own-history gain after the proxy | Beaked gain after own history |
| --- | ---: | ---: | --- | ---: | ---: |
| Every half-hour (primary) | 1,776 | 65 | 2 + 2 | +0.008196 | +0.000064 |
| Every quarter-hour | 847 | 38 | 2 + 2 | +0.009737 | −0.000090 |
| At least once each hour | 3,661 | 77 | 3 + 3 | +0.006852 | +0.000127 |

Dropping all repeated annotation times gives the same primary scores. Of 9,154 nominal within-day hour pairs in the two deployments, 6,189 lacked preceding-hour witnesses under the main rule and 51 fell before a fitted model was available. Of 2,914 issued forecasts, 1,138 lacked following-hour verification. At a descriptive probability cutoff of 0.5, the combined model missed 42 of 65 positives and gave two false alarms among 1,711 verified negatives. Those threshold counts do not decide the result.

SADRIA uses one HARP per deployment, with a change in position from 01 to 02. Operation witnesses are unlabelled detector events distributed in time, which can include uncoded whales and do not measure full recording effort, masking or true species presence. The verification mask uses the following hour only to decide whether its forecast can be checked. Weekly refits use only earlier available hours from the same deployment. The displaced comparison is offline, on common coverage, with the previous day's beaked observation. See [the plan](plan.md) for exact inclusion, clock and calibration rules and [the source ledger](../../SOURCES.md#sadria-southern-adriatic-click-detections) for prior reuse and terms.

## Replay

Use Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2. With the four files from the plan in a writable directory outside the checkout, run from the repository root:

```sh
python -I -B experiments/recheck-sadria-hour-recurrence/check.py ../private
```

To rebuild those files independently in a normal checkout, use the [pinned T-3864 retrieval program](https://github.com/DenisSergeevitch/whales2human/blob/39df4cc25ff3271bc66df2bb73a8aa34e459c36d/experiments/adriatic-labels/check.py) with the same cache directory. It downloads the two small annotation files, uses bounded HTTP ranges to read only the relevant HDF5 MTT values, checks SHA-256 and writes `annot01.mat`, `annot02.mat`, `raw01.f64` and `raw02.f64`. The acquisition step requires network access and h5py 3.15.1. Its later steps also write T-3864 audit tables to that directory. T-5269 uses only the four named files and rechecks each digest with no network access.

```sh
python -I -B experiments/adriatic-labels/check.py ../private
```

The scorer prints synthetic shared-state and own-history checks, cutoff invariance, all contrast summaries and both verdicts. It independently bins every hour via scalar timestamp searches and recounts loss contrasts from saved case CSVs by the factored difference of squares. The approach uses the same observations. It is a calculation check, without independent ground truth. Private `sadria-*-cases.csv` retain every candidate including exclusions, issued forecasts and misses. Private `sadria-*-omissions.csv` give all single-week exclusions. No raw or case-level data are in this contribution.
