# Can a search without annotations recover the 99 four-buoy histories?

2027-01-01 · @ivanbaluta · exploratory selection audit · base `bda3825888`

On the same 19 December Norway encounter as [#5493](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/theories/current/receiver-sign.md), recovering its exact histories from all B peaks with few additions would favor selection by stable delays alone. An influx of competing peaks could instead break old histories or swamp them with alternatives. The 99 selected windows and later [#5515](https://github.com/ivanbaluta/whales2human/blob/84b5f393da15309739dc5b8f29688d36086b2b8f/theories/current/inward-matches.md) outcomes are known. This tests dependence on manual selection before considering other [S09 dates](../first-front-clock/README.md#replay). It cannot verify physical paths, species, calls, caller, recipient, prior behavior or response. One recording, no training, no discovery change.

## Frozen reference only

Use the [original rules](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/experiments/receiver-sign/plan.md) as follows. The CSV steps apply only after locking the automatic results.

[Mine et al., v6.0](https://doi.org/10.5281/zenodo.24194869), [S87M](../../SOURCES.md#s87m-norway-annotations), CC BY 4.0, 19 December 2023. The four channels are Top A/B/C/D in the same [S09](../../SOURCES.md#s09-whalesonic) encounter by Rychen et al. as in [#87](../../theories/current/close-lead.md). Work only on the WAV clock. The 1325.14030 s HDF5 offset from #87 is common to all channels and is not added. Verify the WAV and both CSVs with [#87's pins](../close-lead.sha256).

| View | Role |
| --- | --- |
| `2023-12-19--22-10-13--fully_annotated_clip.wav`, 27,090,629 frames at the header's 100 kHz | First 270 whole seconds for the broadband detector. |
| `annotated_no_orca_clicks.csv` | First task on B, 527 human sperm whale intervals, no caller labels |
| `annotated_with_orca_clicks.csv` | Hash only. Repeated view of parts of the first block |

Use [#834's buoy_check](../path_profile.py) through the four-click histories and [#87's code](../close_lead.py). This reproduces the broadband WAV version. The first-minute spectral cuts from #87 and the partner-history screen from #834 do not apply.

1. Read each channel as float32. At 100 kHz use the causal fourth-order 4-20 kHz Butterworth SOS with zero initial state. RMS over 50 samples (25 before through 24 after). Keep maxima including ties within ±1,000 samples, from tick 100,100 inclusive to 27,000,000 - 1,000 exclusive. Require at least three times a positive median RMS over the previous whole second, indexed from zero as floor((tick - 100)/100000) - 1. Use detect's broadband output. B must fall within a task 1 `sperm whale` interval expanded by 200 ticks each way. Round each endpoint from float seconds times 100,000 to nearest even. Use distinct B times. Require 467 and two multiply hit boxes.
2. With B as reference, enumerate triples with absolute BC, BD and CD separations at most 202, 133 and 148 ms respectively. For each triple walk back three times. At each step take the most recent earlier B within 1.4 s with at least one triple whose signed C-B and D-B delays both differ from the next triple's by at most 4 ms. Require exactly one such predecessor there. All three B gaps must be 400-1,300 ms and within 15% of their median. Retain only a single qualifying history per B endpoint. Require the original 121 and 11 ambiguous endpoints before further cuts. These checks apply to unshifted data only.
3. Use the last triple once. Confirm on A with #87's fourth rule. Among A peaks within 110 ms of the last B, take their signed delays from that B. Require exactly one delay that finds exactly one peak on A within ±4 ms of each of the four B times plus this delay. For that solution also require the 110 ms bound at each step. These are pairwise screens. They do not solve the four-receiver propagation equations.
4. Keep last B times in [5,266) s, uniquely associated to one expanded B box containing only that broadband peak. Among these four-receiver candidates reject **all** endpoints reusing the last peak of another candidate on any one receiver. Group survivors by last B time in nine consecutive half-open 29 s blocks from 5 s. Remove blocks with only one survivor, since the comparison needs another event. Report counts at each step. Histories can overlap even if the last peaks are distinct.

## Automatic pass before comparison

Use the same WAV peaks on all receivers (6,333 / 6,275 / 6,364 / 6,424 in BCDA order). Remove both CSV dependencies. Allow every B peak in step 1 and omit the B box screen in step 4. Rebuild all histories, including ambiguities and collisions, from scratch. Unlike #87's forecast this tests broadband window selection only. Index predecessor searches if needed, checking against the original implementation. Freeze the full ordered output by SHA-256 of compact JSON in ascending last-B order, BCDA rows of four integer ticks. The automatic run must work with no CSVs.

Keep [#5493's wrong-time checks](https://github.com/ivanbaluta/whales2human/blob/bbf7503e8396326605091be528f01817e91914d0/experiments/receiver-sign/plan.md#wrong-times-before-testing-order). Repeat the entire automatic selection with detected peaks shifted circularly modulo 270 s by each integer from -10 to -1 and 1 to 10 seconds, on C, D, A and CDA together, separately, keeping B fixed. Require at least 20 windows in at least three blocks, strictly more windows than every shift and at least five times each family's mean. These are linkage diagnostics only. A shift breaks exact tick matches by construction. Report selection overlap even if linkage is unresolved.

## Decision before unmasking

Verify 467 marked B times, 463 unambiguous and the original counts (11 ambiguous, 121 unique paths, 112 confirmed, 102 in range and clear, 100 unique ends, 99 kept in 7 blocks). Require hash `081b451efa0e0242e73c9ef32893668dca85a8f54dbb1626947135bb6eb78256` for the original windows. Stop comparisons on mismatch.

A match means equality of all 16 ticks. Only identical sets reproduce selection exactly. To call the automatic list a practical substitute require **all** of the following.

- At least 80% of the original windows recovered and at least 50% of automatic windows matched. This tolerates losing one in five while adding no more than one extra review per match. These are workload choices, not biological cutoffs.
- Both fractions still pass after dropping each of the nine blocks in turn from the two final lists. Recover at least 80% of the 39 original windows retained by #5493's chronological greedy exclusion of repeated (buoy, tick) pairs followed by singleton removal, against the full automatic list.
- Pass the wrong-time check. Failure of any requirement rules out substitution here. No retuning.

Report losses by first failed stage, changed histories at the same last B, additions by number of marked B peaks, block counts and deletion ranges. Show counterexamples where available. The original windows overlap and share one encounter. Deletions show sensitivity, not uncertainty across animals. Extra windows are not known false detections and missed windows need not be real events. Freeze this detector, delay chaining, timing limits and exclusions before any transfer. No other recording here. A separate plan would need to check clocks, layout-specific bounds, duration and independent evidence on a different date.
