
# Does tagged heading change after a scheduled sonar start?

T-89 · [#5303](https://github.com/DenisSergeevitch/whales2human/pull/5303) · @SeiOkami with Codex · 2026-12-31 · [Frozen plan](plan.md)

Across 11 reused Norwegian encounters, the sustained departure from each wearer's heading forecast averaged **20.98° at scheduled active starts and 18.54° in matched quiet windows**. The difference was **+2.44°** (95% encounter bootstrap interval **−10.27° to +17.40°**). The registered verdict is **inconclusive** because only four encounters had a matched pre-onset comparison, below the required six. The primary estimate also missed the 10° support threshold, and the interval includes 10°.

The forecast extrapolated a damped version of the whale's own recent circular turn. When both later minutes departed in the same direction, the score took the smaller absolute departure after downweighting near-vertical minutes. Opposing or zero residuals scored zero. Quiet windows were matched on six earlier depth, pitch and turn readings from the same tag. Each encounter counted equally.

| Comparison | Cases or matched tags | Encounters | Mean difference in degrees | 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Active versus matched quiet | 20 cases | 11 | +2.44 | −10.27 to +17.40 |
| Silent ship approach versus matched quiet | 5 cases | 5 | +11.05 | −5.82 to +28.17 |
| Active minus six-minute lead on common support | 7 cases | 4 | +23.37 | −5.58 to +66.88 |
| Active minus silent on common tags | 4 tags | 4 | −9.01 | −36.47 to +23.26 |
| Active versus quiet with both post pitches within 60° | 16 cases | 10 | +1.65 | −12.86 to +17.84 |
| Active versus quiet without post pitch weights | 20 cases | 11 | +1.36 | −11.90 to +16.63 |
| First eligible active start per tag versus quiet | 12 cases | 11 | +6.54 | −13.44 to +29.54 |

Among active starts with intact schedule windows, 16 of 48 lacked eligible movement history and 12 more lacked a quiet match. Three further candidate boundaries failed the schedule or clock check. Among nine silent starts with intact schedule windows, two lacked movement history and two lacked a match. No matched active or silent window lost a follow-up reading. Twenty active cases on 13 tags used 53 quiet-reference slots filled by 52 distinct tag–time windows. Thirteen active cases lacked a scored lead, nine for time, flag or movement coverage and four for missing matches.

Only five active cases and four of 11 encounter means were positive. Omitting the largest positive encounter changed the mean to −2.08°. The one-sided sign-flip reference was 0.377. On the four tags with both kinds of pass, silent approaches had the larger estimated departure. That comparison leaves the effect of vessel approach unresolved. The bootstrap reflects variation among the covered encounters conditional on the selected records and matches. It cannot account for unmeasured exposure timing, actual receipt, compass changes or selection of eligible movement histories.

## Replay

Use the [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) heading extract adapted in [#3847](https://github.com/DenisSergeevitch/whales2human/pull/3847), CC BY 4.0. Credit Burslem, Miller, Isojunno, the Norwegian field and acoustic audit teams, and @codeproger. Both programs verify the input digest and can read the pinned file from Git in a sparse checkout. The synthetic check gave 0° for a continued turn, 40° for a planted sustained deviation and 0° for a one-minute deviation. The independent implementation recovered all 50 active, silent and lead match decisions, the encounter contrasts and the exact sign-flip count.

```sh
python -I -B experiments/recheck-s2648r-sonar-persistent-heading/score.py --self-test
python -I -B experiments/recheck-s2648r-sonar-persistent-heading/score.py
python -I -B experiments/recheck-s2648r-sonar-persistent-heading/check.py
```

[What would resolve the heading forecast](../../theories/current/sonar-persistent-heading.md)
