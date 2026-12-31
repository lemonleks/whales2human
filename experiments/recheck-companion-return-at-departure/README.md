# T-2405 · Forecasting a dive return after a possible meeting at the surface

31 December 2026 · @SeiOkami with OpenAI Codex · [#5306](https://github.com/DenisSergeevitch/whales2human/pull/5306) · [frozen plan](plan.md)

The companion forecast missed the fixed target in the March 2007 close cohort. After overlapping gaps between listed deep dives, the mean absolute error went from **6.78 to 9.52 minutes** when the forecast added the companion's expected return. It increased after disjoint gaps as well, from 5.97 to 8.44 minutes. Removing one tag from both roles reversed the overlap result. The forecast was evaluated on the completed-dive roster of two previously used deployment cohorts.

## What was forecast

At the later whale's departure, we predicted its return from the lengths of its own completed dives following similar prior workloads and gaps. The companion forecast moved that prediction halfway toward the earlier diver's return as estimated from its own completed dives of compatible length. Both forecasts used the same events available at the later departure. The preceding gaps allow a possible surface meeting when they overlap throughout the two-minute relative clock stress. The records establish overlap of listed gaps. Physical proximity at a particular departure is unobserved.

## Results

| Cohort | Gap relation | Dives | Own error (min) | With companion (min) | Mean gain (min) | Median gain (min) | Companion forecast worse |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March, close | Overlap | 26 | 6.777 | 9.523 | −2.746 | −2.621 | 17 |
| March, close | Disjoint | 105 | 5.975 | 8.437 | −2.462 | −2.358 | 68 |
| April, mostly distant | Overlap | 75 | 6.228 | 7.688 | −1.460 | −1.833 | 46 |
| April, mostly distant | Disjoint | 159 | 5.380 | 8.649 | −3.270 | −3.842 | 107 |

Positive gain is minutes of absolute error saved. The remaining cases in every row improved and none tied. In March the overlap-minus-disjoint gain was −0.284 minutes raw and −1.594 after giving equal weight to ten cells with the same later whale and elapsed phase of the companion's dive. All four later whales contributed cells. The April cohort is descriptive. Matching its overlap and disjoint cases by later whale and phase gave +2.740 minutes, with negative absolute gains in both strata.

| Cohort | Indexed B onsets | No eligible A | Ambiguous overlap | Inadequate B history | Inadequate A history | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March, close | 228 | 55 | 34 | 0 | 8 | 131 |
| April, mostly distant | 515 | 212 | 42 | 3 | 24 | 234 |

No pair lacked a preceding gap after A was selected. Four distinct A tags and four distinct B tags contributed to both March strata. The B and A predictors reused 69 and 96 distinct historical dive rows respectively in March overlap, and 151 and 186 in March disjoint. On the 24 March overlap dives with both A history windows available, the error with A's recent history was 9.572 minutes and with its older history 9.833. For the 95 comparable March disjoint dives the errors were 8.357 and 8.857. The distinct history counts, all cells, tag results and clock-shift results are printed by the replay.

## Sensitivity and implication

Deleting each later whale in turn left the overlap gain between −4.445 and −1.140 minutes. The raw contrast ranged from −1.524 to +1.636 minutes and the phase-adjusted contrast from −3.010 to +1.185. Each of eight single-tag clock shifts left the overlap gain negative, from −3.536 to −1.435 minutes. The estimated contrast between the strata could reverse under those shifts.

Removing tag 4405963 in **both** roles and reissuing changed the March overlap gain to +1.337 minutes over 11 overlapping gaps, with +2.187 minutes for the phase contrast on 11 overlap and 60 disjoint cases. Removing only the 4405841/4405963 pair left the overlap gain at −0.964 and the phase contrast at −0.540 minutes. These are changes within one close cohort. The tag-omission and clock ranges describe sensitivity within that cohort and give no population interval.

The result concerns this particular halfway adjustment and its recent-dive estimate. Surface scheduling and underwater coordination remain open. The original [T-2405](../../theories/current/up-together.md) timing comparison remains unresolved. A next test would need another independently synchronized close group with continuous depth and direct observations of the preceding surface interaction. Acoustic source and receiver attribution would require additional measurements.

## Replay

Run from the repository root with Python 3.10 or later and Git. Both commands read the pinned derived manifest from local history. No raw pressure download is needed.

```sh
python -I -B experiments/recheck-companion-return-at-departure/score.py
python -I -B experiments/recheck-companion-return-at-departure/check.py
```

Expect `close overlap n=26 own=6.776923 peer=9.523397`, `verdict=MISSES_TARGET` and `Prefix invariance n=365; three planted checks passed`. The scorer used per-tag indexed lookup. The separate event-stream verifier used rational arithmetic and recovered the same eligibility counts and all 28 case digests, including the shifted and omitted-tag rosters. The three synthetic checks cover a disagreement that favors the added forecast, equal forecasts, and an ambiguous gap. Truncating or moving future observations while preserving each observed prefix left all 365 issues invariant. The scorer accepts `--cases` for a private audit table of all outcomes and forecasts, including misses.
