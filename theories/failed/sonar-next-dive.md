# T-89 · Does active sonar forecast a later return to depth?

2026-12-31 · @SeiOkami with Codex · [#5349](https://github.com/DenisSergeevitch/whales2human/pull/5349) · Directional forecast unsupported on reused encounters

After two shallow minutes following a documented deeper excursion, tagged sperm whales began a new sustained dive within six minutes in 2 of 40 matched active-pass opportunities and 0 of their 40 quiet reference uses. The rates were 2.22% and 0% with equal weight across encounter components. The difference was **+2.22 percentage points** across 15 components, with a 95% component bootstrap interval of **0 to +5.56 points**. This misses the registered prediction of −10 points or lower. Two components had +16.67 points and 13 had zero. Omitting any component left +1.19 to +2.38 points. Omitting the one with most matches left +1.19 points.

The forecast conditions on a documented return to shallow water. Matching used the same tag's baseline before its first recorded exposure, the previous excursion's duration and depth, and earlier shallow history. The 40 active cases covered 20 tags and 35 tagged passes, with 33 unique quiet episodes. In the separate silent comparison, 0 of 13 silent opportunities and 1 of 13 quiet references began a dive. The equal-component difference was −12.5 points across eight components, with a bootstrap interval of −37.5 to 0 points. One component accounts for that negative difference. These comparisons use different sets of tags and quiet episodes.

The paired active–silent comparison used seven pairs from seven tags and five date components, each with its fixed quiet reference (10 unique quiet episodes across 14 uses). All four sets had zero observed dives within six minutes. The difference between the matched contrasts was 0 points and every silent pass came first. Its zero-width empirical bootstrap reflects the observed ties. The sample provides no specific sonar-versus-vessel inference. A zero rate in the primary quiet references also leaves no observed room for a 10-point reduction. The registered forecast missed, and the sample leaves open a delay in a broader set of surface intervals.

Pressure was complete in all matched windows. The active result retained four active horizons and four quiet horizons whose schedule status changed before six minutes had elapsed. Treating any non-continuing horizon as unknown at its original weight leaves an active-minus-quiet range of **−7.78 to +16.67 points**. The corresponding silent-minus-quiet range is −12.50 to +20.83 points, and the paired range is −40 to 0 points. These bounds condition on the original matched opportunities, and repeated references share one adjustable outcome. They show what the trajectory data establish if post-pass observations lose their assigned exposure meaning.

The pressure screen found 755 surface returns, of which 71 were active, 19 silent, and 276 clean quiet. It rejected 345 returns outside the prespecified arm definitions, 43 with disqualifying quiet history, and one with unknown pass start. Another 31 excursions ended without a documented shallow pair. Matching excluded 31 of the 71 active and six of the 19 silent opportunities. Prior pressure, shared context, pass order, and whether an animal heard a pulse remain distinct questions. A next test would need independent counterbalanced passes with continuously observed pressure, timed arrivals, and a useful expected rate of re-entry in the prespecified reference horizon.

[#4648](https://github.com/DenisSergeevitch/whales2human/pull/4648) compared upward depth changes at active and silent starts, and [#4924](https://github.com/DenisSergeevitch/whales2human/pull/4924) studied interruption of ongoing descents. This test starts after a new shallow episode and predicts a subsequent dive. The [parent positive-control track](positive-control.md) remains open.

## Replay

[Plan](../../experiments/recheck-sonar-next-dive/plan.md) frozen in `9002339b5977c15c398493b48c819ddf28ac4ea3`. [Scorer](../../experiments/recheck-sonar-next-dive/score.py) frozen in `3ca965cd7caa6f48a8dec3c29aacff293425edcd`. [Independent recount](../../experiments/recheck-sonar-next-dive/check.py) enumerates runs of shallow minutes directly from the pinned pressure table and rebuilds the matches and exact bounds using rational weights. The two programs agreed on every matched anchor and reference. [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), OSF `g698z` v1, CC BY 4.0, from Burslem, Miller and Isojunno and the Andenes and 3S field and acoustic audit teams. The repository input is the extract from [#3847](https://github.com/DenisSergeevitch/whales2human/pull/3847). All observations are reused. No case rows are published here.

```sh
python -I -B experiments/recheck-sonar-next-dive/score.py --self-test
python -I -B experiments/recheck-sonar-next-dive/score.py
python -I -B experiments/recheck-sonar-next-dive/check.py
```

Expect `ACTIVE matched=40 complete=40 groups=15 mean=+0.022222`, `VERDICT UNSUPPORTED; specificity=UNRESOLVED` and `CHECK_PASS active=1/45 phase=[-7/90,1/6] silent=-1/8 paired=0`.
