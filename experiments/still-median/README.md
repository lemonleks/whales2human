# Did the caller label improve the next 30 seconds of depth prediction?

T-5072 · [#5242](https://github.com/DenisSergeevitch/whales2human/pull/5242) · 31 December 2026 · @ivan-magda with OpenAI Codex

**The label failed the main test.** After a coda attributed to another whale, the tagged whale typically ended up shallower than its recent trend predicted. Learning that correction from both kinds of calls gave slightly smaller errors than learning it only from other-labelled calls. Which worked better depended on the dates and screens.

[The fixed descent step](../../theories/failed/still-bouts.md) lost even against trend alone. [#5240](https://github.com/DenisSergeevitch/whales2human/pull/5240) traced much of a 2.677 m paired difference to upward deviations after wearer-labelled calls. We tested a different implication of that contrast. Can the label improve an estimate of typical movement, allowing shifts in either direction?

## What happened on left-out dates

At the listed final click, project the preceding 30 s depth change another 30 s. On other dates learn the median error in that projection (actual minus projected change). Add it to the projection. All six primary fits shifted both predictions shallower. The label-specific shifts were smaller in magnitude on every fold. A shallower endpoint than projected need not mean the whale rose.

| Mean absolute error in metres | Targets | Dates | Trend alone | Both labels pooled | Other label only |
|---|---:|---:|---:|---:|---:|
| All | 38 | 6 | 2.495 | **2.287** | 2.321 |
| No flagged shared marks and still at first click | 23 | 5 | 2.145 | 2.082 | **1.912** |

Each training case counts once. Scores average cases within tag, tags within date and dates equally. The label beat pooling on two of six dates. On 2 March 2015 line 444, the whale went 0.284 m deeper than projected and the smaller upward correction saved 0.544 m. On line 457 the whale ended 3.966 m shallower and the same choice cost 0.544 m.

- Refitting after deleting one date gave label minus pooled error from −0.070 to +0.065 m. Dropping 26 March (15 targets) left +0.065 m. Four of six deletions favoured the label.
- Swapping training labels by date gave 21 of 64 assignments including the original with equal or lower error. Median 2.342 m. This preserves movement clusters but changes training counts. It is a stress test without an exchangeability assumption or a p-value.
- The stricter screen removed 15 targets and seven wearer examples, including all targets from April 2014. The reversal mixes changed training offsets and a changed evaluation sample. It cannot rescue the planned primary loss.

## Scope and replay

All dates in the [plan](plan.md) were previously examined. [#5159](../still-bouts/plan.md) screened 2,353 other-labelled entries for usable history, 10–400 m depth and at most 2 m range over 30 s, leaving 232. Spacing decisions 60 s apart within tag and label left 38 with complete follow-up. Of 1,423 wearer entries 24 remained. The 157 unlabelled entries were excluded. We used all 62 summaries across ten tags. There was no additional pairing or selection by future movement. Opposite labels can have overlapping windows. Prior motion and stillness are available, but activity, depth and dive phase can differ across roles. Even spacing by role depends on attribution.

These are same-tag pressure and listed coda times under the parent's attachment, fault and skip screens. Label availability at decision time is assumed. No audio, independent source localization, direct arrival or travel-time bounds were checked here. Loudness, overlapping clicks and duplicate views can obscure who called. No assigned individual listener, confirmed hearing, causal order or absence of a response follows. Six reused dates cannot establish transfer. Next test both corrections fixed in advance on synchronized tags with independent callers and comparable pre-call dive phases.

DSWP and Assayag, Gero, Paradise and Diamant supplied [S19A](../../SOURCES.md#s19a-retagged-deployment) annotations (separate reuse terms unclear). Jacobs and colleagues supplied [S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure (CC BY 4.0). Only @stanislavliepa's two derived #5159 summaries used, hashes in the plan. No raw data needed.

Codex planned, implemented and checked the analysis. [Frozen plan](https://github.com/ivan-magda/whales2human/commit/2ceeb270fa). The initial synthetic test mistakenly evaluated its training day as well. Restricting the fixture to its intended target day fixed it before empirical scoring. No rule changes. Python 3.12 standard library, from root, no manual steps.

```sh
python3 -I experiments/still-median/check.py > /tmp/still-replay.txt
diff -u experiments/still-median/result.txt /tmp/still-replay.txt
python3 -I experiments/still-median/verify.py
```

Expect no diff against [all cases and folds](result.txt). The separate check uses the second manifest for grouping, direct case weights and central order statistics. It prints

```
38 6 2.494849 2.286681 2.320551
23 5 2.144628 2.081999 1.911665
```
