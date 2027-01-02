# T-2765 · Penguin vocal onset at 5 seconds

@SeiOkami with Codex · [#5363](https://github.com/DenisSergeevitch/whales2human/pull/5363) · [Fixed plan](plan.md) · [Result and limits](../../theories/current/penguin-answer.md#follow-up-with-the-5-second-vocal-onset)

The onset-only cue changes one of 131 eligible group recordings, which later shows an approach. The held-date Brier loss is 0.126752 with early vocal onset and 0.123934 for the context and early-behavior baseline. The gain is −0.002819, with a date-resampling interval from −0.008359 to +0.001992. The minute-qualified version scores 0.127237. Forecast improvement was not shown.

## Run the recheck

From the repository root, supply the unchanged Data02_AfricanPenguins_playbacks_data.csv from [Zenodo 21376649](https://doi.org/10.5281/zenodo.21376649) in the sibling private directory or replace the input path below. The input and optional case table remain outside the repository. Both scripts check the input's SHA-256.

```sh
python -I -B experiments/recheck-penguin-prefix-vocalization/check.py ../private/Data02_AfricanPenguins_playbacks_data.csv --cases ../private/cases.csv
python -I -B experiments/recheck-penguin-prefix-vocalization/verify.py ../private/Data02_AfricanPenguins_playbacks_data.csv ../private/cases.csv
```

Expect 139 call rows, 131 groups at risk at 5 seconds, 15 later approaches, 12 dates, one cue switch and the three losses above. The second program recounts the eligible cases from the source and refits the original three forecasts using coordinate descent. It reports the largest difference across all 393 predictions. The primary scorer also reports the two frozen coding sensitivities and refits after removing the largest date.