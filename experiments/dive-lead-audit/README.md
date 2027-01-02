# The dive forecast often worked half a minute before the call

T-5589 · [#5589](https://github.com/DenisSergeevitch/whales2human/pull/5589) · 1 January 2027 · @eugeneasib with OpenAI Codex

[Fixed plan](https://github.com/eugeneasib/whales2human/blob/7e2e0486b2c4b01d29c1c997632341d19a92cb82/experiments/dive-lead-audit/plan.md) · [Results and counterexamples](result.txt) · [Independent check](recount.py)

**The original W02 scores reproduced. The cost of using older movement remains unresolved.**
For 40 of 43 eligible excursions, every five-second speed measurement ending one to 31 seconds before the first click, in one-second steps, gave the correct binary forecast. The two endpoint windows each scored 41/43. They failed on different trips.

## What we reproduced

[W02](../../discoveries/dive.md) asks whether a caller will stay down for twenty minutes from its fifth click. A return starts when the tag spends five seconds continuously at 10 m or shallower. We froze the 45 [published calls](../dive-events.csv), including the ambiguous assignments, and independently reconstructed all 135 tempo, speed and outcome flags from the dialogue table and raw pressure. A five-click opening under half a second predicted 42/45 correctly. Descent at 0.9 m/s or more predicted 43/45. The joint comparison in [#224](https://github.com/DenisSergeevitch/whales2human/pull/224) therefore has the same five disagreements. We did not reselect calls from the full archive.

[Earlier work](../w02-click-five-movement-clock/README.md) asked if fresher measurements within the call helped. We kept the published speed cutoff and moved the measurement progressively **earlier**, keeping the call and outcome fixed. This tests how much the motion comparison relies on its proximity to click one. All forecasts are conditional on identifying these retrospective opportunities. We cannot predict at the earlier time that a coda will occur.

## Why the tie is deceptive

The longer history and attachment checks removed row 1532, beyond the usable part of sw078c, and row 3517 on sw119b. For row 3517 the extended raw window overlaps the [flagged pressure samples](../pressure-faults/faults.csv) at 1021.2–1021.3 seconds. We required complete coverage even between the two endpoints. The table shows correct predictions for the same retained observations.

| Recording date | Trips | Away | Tempo | Ends 1 s before | Ends 31 s before |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 2 | 2 | 2 | 1 |
| 2014-04-24 | 3 | 1 | 3 | 3 | 3 |
| 2014-04-29 | 1 | 0 | 1 | 1 | 1 |
| 2015-03-02 | 9 | 5 | 7 | 8 | 8 |
| 2015-03-19 | 6 | 2 | 6 | 6 | 6 |
| 2015-03-26 | 10 | 3 | 10 | 10 | 10 |
| 2015-03-31 | 12 | 7 | 11 | 11 | 12 |
| Total | 43 | 20 | 40 | 41 | 41 |

Row 232 defeated both endpoints. The earlier speed failed on 3290, one of two trips that day, and recovered 2472, one of twelve. Giving each date equal weight reduced accuracy from 97.22% to 91.27%. Tempo gave 95.63%, always predicting away gave 44.37% and always predicting return gave 55.63%. Reweighting changes which rule looks stronger.

The equal-date loss was 5/84, or **5.95 percentage points**. Flipping the signs of seven whole-date contrasts gave 64 of 128 sums at least this large. Only two dates had nonzero differences. Omitting 16 April reversed the loss to −1.39 points. Omitting 31 March raised it to 8.33 points. The planned five-point tolerance was crossed in both directions. The diagnostic assumes exchangeable date signs, a strong assumption with repeated animals. A tie in total hits cannot establish equivalent accuracy.

## What changes the answer

* At extra lags of 5, 10 and 15 seconds, the speed rule scored 43/43 each time, including both original speed misses. Selecting one of these lags now would use known outcomes. Through 60 seconds of extra lag only 33 trips remained correct throughout. Row 1854 recovered after an intervening miss. Overlapping windows are repeated views of one trajectory.
* Removing both [disputed caller assignments](../../discoveries/dive.md) left 39/41 for each endpoint and a loss of 5.71 points. Dropping sw106b removed the older window's unique error and was the only one-tag deletion to meet the preservation criterion. No deletion established degradation.
* Moving both the pressure history and the outcome clock one second either way excluded two further trips, 1498 and 1919, at 10 m or shallower on one clock each. On the common 41, neither outcome nor endpoint vote changed.
* A positive change of any size gave 26/43 at the original window and 29/43 at the earlier one. Direction alone often failed on these dates. The [later-date](../../discoveries/dive.md#later-dates-held-test) post hoc separation by sign concerned different trips.

These are reused, outcome-known observations across seven dates. Several tags can record a shared descent. Assignment to the wearer inherits the original annotations and estimates of when the instrument was attached. No sound paths, new identities, hearing or responses were established. [Dive intentions](../../theories/current/dive-intention.md) still require independent recipient evidence. A useful next test would freeze both lags on new synchronized tag pairs, count shared descents once and compare tempo within similar speed histories, especially around turns.

## Inputs and replay

Use the original files with the names printed in [result.txt](result.txt) under `DATA/S06` and the dialogue CSV under `DATA/S01`. The [input list](../inputs.sha256) identifies their hashes. Keep the project's [attachment estimates](../behaviour-labels/deployments.csv), pressure faults and event list at the revisions checked by [panel.py](panel.py). The complete selection, clock caps and decision rules are in [plan.md](plan.md).

* [S01](../../SOURCES.md#s01-dominica-dialogues) · Shane Gero and the Dominica Sperm Whale Project collected and originally annotated the records. Sharma et al. with Project CETI and DSWP curated the dialogue release, revision `7228c8e`. Use `sperm-whale-dialogues.csv`. The paper is CC BY 4.0. Separate table terms are unclear.
* [S06](../../SOURCES.md#s06-depth-and-posture) · Jacobs et al., *The active space of sperm whale codas*, Mendeley Data v2, CC BY 4.0. Use only 10 Hz pressure from the twelve listed MAT files. The [movement recordings](../../SOURCES.md#s06-depth-and-posture) share the same deployments as the annotation rows. No external files are redistributed.

From the repository root with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0, substitute the input directory for DATA.

```sh
python -IB experiments/dive-lead-audit/replay.py DATA
```

[Seven synthetic tests](test_leads.py) precede the reconstruction. [The independent reader](recount.py) uses rational timing, a majority of five raw samples for each shallow flag and a consecutive-run counter. The primary reader uses floating-point clocks, trailing medians and cumulative sums. They matched all 135 original decisions and 20,252 speed and direction votes including clock variations. The second count also reproduced the date loss and exact tail. Two full replays matched the saved transcript.
