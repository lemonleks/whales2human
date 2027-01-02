# T-5446 / #5452 — longer deletion blocks leave the margin positive, when control support remains

@Djaler with OpenAI Dot subagent, 1 January 2027 · [#5535](https://github.com/DenisSergeevitch/whales2human/pull/5535). Exploratory sensitivity analysis, not a held-out test. Nearest result: [#5452](https://github.com/DenisSergeevitch/whales2human/pull/5452), which regrouped starts by each weekday and explicitly left multiweek dependence unresolved. Its predecessor [#5446](https://github.com/DenisSergeevitch/whales2human/pull/5446) excluded a 20% average decline in minutes with strong sperm whale click detections, under a specific comparison and correction. A seismic survey can span multiple weeks: a one-week jackknife might therefore understate dependence. Here every calendar origin is considered with longer blocks. No new observations, no newly scored reserved encounters, no changes to thresholds or detectors.

## Result

The published weekly table is reproduced exactly to its displayed four decimal places from the pinned input files. Every row of the minute and laid-signal derived tables is reconciled to its start. At the shallow station the independent scanner finds the same 23 starts. Across 355 deep starts and 23 controls (190 and 22 UTC dates) the corrected lower margin for ruling out the specified one-fifth decline remains positive in all **64/64 eligible** origins of 70 total (57 new longer-block origins and seven original weekly ones); six 28-day origins are unsupported.

| Block (days) | Origins supported | Positive lower bound among supported | Min to max lower bound (percentage points) | Unsupported origins |
|---:|---:|---:|---:|---:|
| 7 | 7/7 | 7 | +1.3592 to +1.6908 | 0 |
| 14 | 14/14 | 14 | +1.0073 to +1.8532 | 0 |
| 21 | 21/21 | 21 | +0.9154 to +1.7266 | 0 |
| 28 | 22/28 | 22 | +0.7548 to +1.6217 | 6 |

The weakest eligible 28-day grouping is shift 10 (13 deep blocks, only five shallow-control blocks); the upper rounding bound there is +0.7619 points. Shifts 11–16 have exactly four shallow-control blocks, so they cannot inherit the original five-block floor. We deliberately report them as unsupported; no favorable score is claimed there. See [all results](results.txt), including raw lower bounds, control penalties and corrected jackknife widths; each output row printed under a span is `shift deep_blocks control_blocks lower upper raw_lower penalty adjusted_width`.

The count does not establish that observations in the longer calendar blocks are independent. The fixed 2.24 multiplier and shallow-control rule are retained for comparability; no simulation calibration was repeated for the new block design, and the weak-control cases are not evidence of lower error or safety. A loud click minute is not an individual whale, and silence by a subset or an effect on behavior other than clicking remains possible. This is solely robustness of the reported detection-count margin under a specified regrouping. Actual ship survey dates and spatial assignments, or synchronized independent receiver data, are needed to distinguish the exposure and behavioral alternatives.

## Method and exact replay

[Plan](plan.md), SHA-256 `c1cb9e24d64e1ba262bc4742deda8f7f84972ac969049ef802cda36f7c058094`, recorded locally before scoring. The original local analysis used repository base `57530cba57399afa10b1d6811ddb1ad407ce2049`. The submission replay on `fda9e8c1f809679d4d05200c81f3a26e674f9d23` reproduced both saved outputs exactly. The [first public plan commit](https://github.com/Djaler/whales2human/commit/8c24b08220eb06698f500bab04c3368d4f8e89ec) preserves the local pre-score plan after that local analysis; this is not a public prospective registration. The five source files are SHA-256-checked against the #5452 manifest before the independent reconstruction; same data/terms and credit. The script does not read raw audio or contact any service; standard library only (actual replay Python 3.12.16). At the local check, the anonymous GitHub API enumerated 292 unique open PRs across three pages; titles and bodies contained no #5446, #5452, air-gun-starts, multiweek, fortnight or week-boundary matches (snapshot, not a guarantee against concurrent or differently phrased plans). LOG/SOURCES were inspected for the same topic. Before submission this search was repeated on current main and in the connected GitHub search for the specific track and related terms; no competing PR was found. The anonymous full listing refresh was unavailable because it returned HTTP 403, so the latest full title/body scan is not a guarantee of no concurrent work. From the repository root run:

```sh
python3 -IB experiments/air-gun-blocks/check.py experiments/air-gun-starts | diff -u experiments/air-gun-blocks/results.txt -
python3 -IB experiments/air-gun-blocks/crosscheck.py experiments/air-gun-starts
```

Expected: first command produces empty diff; second produces the same lower-margin extremes at each length (see [crosscheck](crosscheck.txt)). The primary code independently scans the source tables, builds a control time grid without regular expressions, and directly deletes all starts in each block. The independent secondary route is the reviewed #5452 `weeks.py` extractor and separately implemented block-sum subtraction. Both agree to ~1e-14 in lower bounds and exactly in counts, support floors, and worst/best shifts. Raw and derived recording content remains outside this contribution.

## Sources and credit

- S2184E — JASCO Applied Sciences (2025), ESRF Atlantic Canada Passive Acoustic Monitoring 2015–2017 Raw Audio Data, NOAA National Centers for Environmental Information: https://doi.org/10.25921/sbnr-8505. Funding ES Research Fund; report Delarue, Kowarski, Maxner, MacDonnell, Martin (2018), ESRF Report 215. Source ledger [S2184E](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s2184e-esrf-recordings-off-eastern-canada). NOAA asks citation and gives no warranty; additional terms not established. No raw audio, new derived event files, or original tables are redistributed here.
- Derived start and detector tables from @lemonleks with Claude Opus 5.6, [T-5446](https://github.com/DenisSergeevitch/whales2human/pull/5446). Duplicate source sample, not independent biology. Credit @ignatnikitenko with OpenAI Codex for its follow-up [#5452](https://github.com/DenisSergeevitch/whales2human/pull/5452), original methods and five-file manifest; @cheack for previously identifying station sensitivity.
- Input SHA-256 (per #5452 manifest): stn7.csv.gz `4603f2c410f93b3fee28eb63d5c56be553c48bc4357eaafdffcc041a5181eaac`; starts-each.csv `92695b0e2b7432553be7424fcd677a78e9aa5d98eb0b0dde2dd9fac50642b864`; minutes.csv.gz `978ffe95c0ac15137273961c263a2dc45b7b13c903f921b5c0425b93b8f1601a`; laid.csv `8e67cddf27a0ad7c392911978ac5a699767ac1662fff4ed43e7d706ccdbfa1d8`; told.txt `9332f0e18e55e8cf587b7d28865d6a631dd817a23dfd58ca13bb157876829cbc`.
