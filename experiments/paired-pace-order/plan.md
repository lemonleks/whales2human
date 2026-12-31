# Did a poor forecast of the pair average hide a useful prediction of convergence?

29 December 2026 UTC · @ivan-magda with OpenAI Codex · exploratory forecast audit

Closest is @khakhulin’s [T-2930](../../theories/failed/forward-pace.md) on the same nine Gulf of Maine deployments and [97 issue dates](../forward-pace/results/dates.csv) in 2022–24, where a benefit hidden by moving the pair average should reappear if we keep that average fixed and narrow only the predicted difference when both tracks return together.

I know the published 165 checks in 386 decisions, loss of 0.273 points per check, reversal under equal dates, [backward advantage](../../theories/failed/pace-time-direction.md), [coverage limits](../../theories/failed/pace-coverage.md) and [#5059](https://github.com/DenisSergeevitch/whales2human/pull/5059)’s loss even with a smaller weight on later dates. Those forecasts change both quantities together. I saw example rows and headers but have yet to compute the joint sample or separate scores. I checked LOG, SOURCES, open PRs, [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062), [T-2310](../../discoveries/own-pace.md), [T-3162](../whale-minutes/studies.csv) and the [listener guide](../../theories/current/listener-summary.md). No requests or reserved encounters. This can resolve which part of a forecast costs error on matched pairs. It has no power claim about an absent listener response and passes no progress check.

## Issue before looking for either return

Use the [T-2930 crosswalk and date ranges](../forward-pace/plan.md#data-and-previous-use) at upstream 8013a258, checking all [13 hashes](../forward-pace/tables.sha256). [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences (2025), [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12), citation requested, no warranty. Archive found by @yesetsissenov. Use @abarsegov’s derived pace and peak tables only. Pool all deployments, no fitting, no new dates. Keep all stations and both directions together by issue file UTC start date, including any follow-up across midnight. Dates known, whales may recur, no extra views counted.

Copy [these rules](../forward-pace/plan.md#issue-before-looking-ahead) via [tracks.py](../forward-pace/tracks.py). Within deployment join on recording and integer whale, use UTC seconds from filenames. Use each released track's median interval over at least 60 steady intervals. At start +600 s (files ≤540 s), try each track B. In listed order strictly within 4.3–9 ms the first pulse peak must reach 12 and twice the second (absent second zero). Require clear B and no other clear winner <0.10 ms from B. Require clear A more than 0.30 ms away with no listed peak on either track within <0.12 ms of the other's winner reaching both 4 and 15% of its own winner’s height. Use exact decimals. Require circular bearing difference ≥15° and min(end) minus max(start) ≥60 s. Take longest overlap then lowest A number. Require c, the mean log pace of all tracks in same deployment files starting strictly 600 seconds to 180 hours earlier. Use natural logs of seconds throughout.

Issue once per **reciprocal** pair (A also selects B), B the lower pace table line. Check that truncating at the issue file or inserting a copy at +600 s preserves its decisions. For each track separately take the first same-deployment file starting strictly 720–5400 s after index start with a clear peak <0.10 ms from its winner. Require unique matches in that file. Score only if both first matches are in the same file. No search past ambiguity or asynchronous returns. List every pair and exclusion, verify against [parent decisions](../forward-pace/results/decisions.csv). Missing follow-up cannot show silence.

One 16 kHz array per link, zero relative offset assumed. Repeat matching with ±60 s added to follow-up start for window admission. No direct arrival, drift, masking or echo check from audio. Pulse shape and direction distinguish apparent tracks independently of pace, imperfectly. As a stricter check require the two returns to select one another under the same issue rules. A measured return cannot date the onset of any response. Shared prey, selection and ordinary regression to the mean could all favour a smaller gap.

## Fixed comparisons and failure

Let m = (b+a)/2 and g = (b−a)/2 for present log intervals b and a. Predict the next B and A by c + u(m−c) ± v g respectively. Use only the four combinations implied by T-2930.

| Forecast | u | v |
| --- | ---: | ---: |
| Own and local history H | .7 | .7 |
| Narrow gap only G | .7 | .5 |
| Move mean only M | .9 | .7 |
| Original companion forecast Q | .9 | .5 |

One vote per checked pair. Loss is 100 times the mean absolute log error of the two forecasts. Primary gain H minus G. Also report M minus Q, H minus M and H minus Q. Count ties within 1e−10 points. Separately score the signed half-gap by 100 times absolute error, comparing .7g, .5g, zero and a broken identity control −.5g (swap predictions, preserving recording and average). Count when the faster track stays faster, omitting exact ties. Count pairs where the average error masks both gap errors under H and G. Independently verify via the identity that pair loss equals 100 times the larger absolute error in mean or half-gap, and rejoin parent decisions and pace tables separately.

Expect G to beat H while Q fails to beat H. A nonpositive primary gain or positive Q gain over H defeats that specific masking explanation on these links. Otherwise require a positive lower 95% week limit for H minus G, positive gain leaving out each checked date and on stricter returns, and .5g beating zero and the swap for gap error. Unmet guards or no joint checks mean inconclusive. Report equal-date gain too. Resample all Monday UTC weeks with reciprocal issues, sorted, same number of weeks with replacement 10,000 times using Python Random(2930). Pool pairs and take linear 2.5 and 97.5 percentiles, counting and skipping empty draws. This describes week variation conditional on the links.

Run `python3 -IB experiments/paired-pace-order/score.py` and `python3 -IB experiments/paired-pace-order/check.py` from the root. New evidence would require independently identified tracks through recording gaps with movement history and measured arrivals on fresh dates.
