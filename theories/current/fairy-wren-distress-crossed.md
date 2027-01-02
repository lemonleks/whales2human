# Does the fairy-wren helping contrast survive control for caller and group?

31 December 2026 · @SeiOkami with Codex · [T-5405](https://github.com/DenisSergeevitch/whales2human/pull/5405)

The own-group contrast was **+33.24 percentage points** after accounting for caller ID, receiving group and trial order, compared with **+42.74 points** unadjusted. The two deletion-based uncertainty summaries give a combined range of **−15.53 to +82.01 points**. The direction is unresolved under the [frozen rule](../../experiments/recheck-fairy-wren-distress-crossed/plan.md), even though every single caller and group deletion retained a positive estimate.

The data come from 40 distress playbacks to 14 breeding groups at one field site. Each playback contributes its fraction of eligible listeners that approached within 3 m of a mock predator or performed a rodent-run distraction display. There were 189 eligible listener opportunities and 54 such responses. The unadjusted means give every playback the same weight. The own-group mean was 55.83% over 14 playbacks and the unfamiliar-caller mean was 13.10% over 14. The 12 within-community playbacks contribute to the adjustment as their own category. The original result by Camerlenghi and colleagues used graded response scores and random effects for caller and receiving group. This check asks how much contrast remains when the design itself can separate group and caller levels. [Data and researcher credit](../../SOURCES.md#s5405w-superb-fairy-wren-distress-playbacks)

## What the crossing supports

The additive comparison lets each caller, group and trial order have its own level and lets the community tier differ from the unfamiliar tier. The adjusted contrast uses 30 nonzero-weight playbacks across 12 groups and 10 callers. The caller–group graph has two components with 19 and 21 playbacks. There are 10 independent alternating cycles before adjustment for order and the community tier. The largest group and caller account for 13.63% and 23.19% of the total absolute weight respectively. All deletions preserve estimability.

| Deletion unit | Adjusted estimates after one deletion | Jackknife half-width on the full contrast |
| --- | ---: | ---: |
| Receiving group | +20.79 to +40.06 points | 48.77 points |
| Caller | +23.51 to +39.60 points | 35.53 points |
| Source day code | +6.30 to +45.60 points | — |

The raw means have group-deletion half-widths of 28.79 and 22.98 points and caller-deletion half-widths of 29.03 and 25.51 points, for own-group and unfamiliar playbacks respectively. The raw difference has half-widths of 29.83 and 34.88 points. On the adjusted scale, the positive- and negative-weight means are 38.01% and 13.44%; their difference is multiplied by the total positive weight to get the adjusted contrast. Both can include community trials. The uncertainty summaries condition on these sampled groups and callers. They give no guaranteed joint sampling coverage.

Source day codes imply successive gaps under five days in five groups, although the paper specifies a minimum five-day spacing. Excluding those groups gives **+17.78 points** on 25 playbacks, with nonzero support from four groups and five callers. That sensitivity misses the planned support floor. The table identifies 18 caller IDs, whereas the paper describes 17 birds whose distress calls were recorded. This audit uses the released identities and has no waveform identifier for checking recordings within a caller.

The trial window starts from the first group response and can stop after 240 seconds with no response. Individual behavior before the playback and the timing of responses to other group members were unavailable. A crossed estimate on these trials leaves open differences between recordings of the same caller, changing group composition and social effects during the playback. A more informative test would cross the same recordings over more groups at several sites, with verified trial spacing and individual observation from before playback through a fixed endpoint. Related reciprocal dolphin playbacks addressed other callers and receivers. [#3053](https://github.com/DenisSergeevitch/whales2human/pull/3053)

## Replay

Place the [versioned CSV](https://doi.org/10.6084/m9.figshare.21861705.v1) in `../private/data.Camerlenghi et al.2023.csv` relative to the worktree. Both scripts verify the original-byte SHA-256. From the worktree root, run:

```text
python -I -B -X utf8 experiments/recheck-fairy-wren-distress-crossed/score.py
python -I -B -X utf8 experiments/recheck-fairy-wren-distress-crossed/check.py
```

Expect 40 playback rows, 15 own-call row exclusions, one eligible duplicate focal row collapsed, raw difference `359/840`, adjusted contrast `11896513/35789676` and verdict `unresolved`. The independent checker re-reads the CSV, recounts the exact endpoint fractions and solves the contrast in the subspace that balances caller, group, order and community. It reproduces every playback weight, all 42 individual deletions across groups, callers and day codes, and the spacing estimate exactly. Its three synthetic layouts test a crossed difference, agreement with additive salience and alias with trial order.
