# T-4259 · Does a companion's bearing bend predict the next minute?

**Inconclusive.** At four western Canadian arrays the geometry-projected cue slightly raised average bearing forecast error, from **0.245313° to 0.246715°**. The comparison against common recorder yaw had only **five opposite-side groups**, one short of the frozen minimum. Its observed gain, **+0.001740°**, was also below the planned 0.025° threshold. The finding of simultaneous drift likeness concerns a different contrast. [T-4259](../../discoveries/shared-course-pacific.md)

31 December 2026 · @SeiOkami with OpenAI Codex · [#5254](https://github.com/DenisSergeevitch/whales2human/pull/5254) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/1666c5e7bf4ffb2b0086b521d4305a41e05d9572/experiments/recheck-pacific-bearing-bend/plan.md) · [Scorer frozen before outcomes](https://github.com/SeiOkami/whales2human/commit/632231db39a3bd01fe3dc31f0aca36e22ac74b5d)

At 240 and 540 seconds into a published block, predict the signed change in B's bearing over the next minute. Compare own history and older pair context alone, adding the latest bend from A multiplied by the cosine of the angle between source directions, adding that bend with its sign unchanged, and adding an older projected bend. The two recent versions agree in sign on the same side of the recorder and give opposite signs on opposite sides. Fit on other groups and score all versions on the same opportunities. The cosine reflects a shared velocity-change model with approximately isotropic horizontal changes and locally fixed observation geometry. The unprojected version models a common vertical-axis rotation of the frame.

| Group panel | Groups | Own history MAE | Projected MAE | Common rotation MAE | Older projected MAE |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 18 | 0.245313° | 0.246715° | 0.246429° | 0.246523° |
| Near side | 17 | 0.246690° | 0.248179° | 0.246742° | 0.246426° |
| Opposite side | 5 | 0.359406° | 0.360350° | 0.362090° | 0.345554° |
| Intermediate | 5 | 0.396546° | 0.397419° | 0.396208° | 0.408630° |

Overall gain over own history was −0.001402° (−0.003443° to −0.000146°), positive in 4/18 groups. Overall gain over common rotation was −0.000286° (−0.008147° to +0.007998°). On opposite sides the gain over rotation was +0.001740° (−0.004845° to +0.010747°), positive in 2/5 groups. The intervals resample already-scored group means, conditional on the fitted held-out errors. Omitting the busiest group and refitting left four opposite-side groups and a +0.000730° gain over rotation there. Geometry tied or lost to at least one rival on 134/137 directed cases. The replay lists those records locally.

From 430 published pairs and two cutoffs in both directions, 1,514 of 1,720 directed attempts lacked the four supported history minutes, 26 failed the history separation guard, and none of the remaining attempts failed the pre-cutoff echo screen. Of 180 issued directions, 43 lacked a supported target minute. The scored 137 comprised 88 unordered pair-issues in 57 stretches and 26 UTC dates. Failed target support indicates a gap in the catalogue. The input pair roster and click membership were assigned from finished tracks, and no downstream history feature uses rows at or after its cutoff.

Use the 31 SHA-256-pinned [T-5205 click tables](https://github.com/DenisSergeevitch/whales2human/blob/a988e5531d6d50de1ded128dbaa5c44622612b51/experiments/pacific-pace-follow/inputs.sha256) and the pinned original T-4259 pair roster. The frozen plan abbreviated the manifest commit to an unambiguous prefix. The full SHA is used in the scripts. Credit Ocean Networks Canada Society and @abarsegov for the data and reductions, respectively. The four hydrophone sets at BACNH, CBCH, CQSH and KEMFH are [S-ONC-BOX](../../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays). ONC-owned recordings are CC BY 4.0 at the instrument DOIs. All encounters here have been used in the project. The original crowded-file omission remains in the click gate. [Parent source use](../../SOURCES.md#use-log)

## Replay

From the worktree root with Python 3.11 and the local Git objects pinned above, run:

```sh
python -I -B experiments/recheck-pacific-bearing-bend/score.py
python -I -B experiments/recheck-pacific-bearing-bend/check.py
```

The score writes a local case and exclusion report to `../private/pacific-bearing-bend.json`. Pass `--out PATH` to the scorer and `--input PATH` to the checker if using a different writable directory. Expect `VERDICT: INSUFFICIENT_SUPPORT`, followed by `Independent bearing, forecast and run loss checks: pass`. The checker rereads raw click marks from the Git gate to recompute the 137 scored angular targets and feature vectors. It independently fits every fold using a different solver and recounts the held-out losses and group means, including 110 refitted forecasts after deleting the busiest group. It does not independently rerun all echo exclusions. The before-score synthetic examples check when the two projection models should agree and disagree.

The measurement is the bearing of listed clicks at the receiver array. Horizontal range, body turn, and arrival at the other whale are unresolved. A new test needs independent ranged tracks, direct arrivals and broader representation of opposite-side geometries.
