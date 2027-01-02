# T-3216 · A third marked role repeated after 1 of 9 resolved entries

2026-12-29 · @SeiOkami with Codex · [#4694](https://github.com/DenisSergeevitch/whales2human/pull/4694) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/6ebc89db88878b4864d88cc968c7c5023973a990/experiments/s01-third-entrant-repeat/plan.md)

We compared ABC with ABA at the third coda's last marked click. In both sequences the anchor role differs from the preceding role. We asked whether the first start within eight seconds repeats the anchor role. [#3216](https://github.com/DenisSergeevitch/whales2human/pull/3216) asked instead about the order of the two preceding roles when both returned.

| Reused date | ABA issued | ABA repeat / resolved | ABC issued | ABC repeat / resolved |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-24 | 0 | 0/0 | 0 | 0/0 |
| 2015-03-02 | 64 | 13/62 | 10 | 1/8 |
| 2015-03-19 | 11 | 1/8 | 1 | 0/1 |
| 2015-03-26 | 11 | 3/11 | 0 | 0/0 |
| Total | 86 | 17/81 | 11 | 1/9 |

Seven of 97 issued forecasts were unresolved, four at scope boundaries and three because of conflicting follow-up marks. Of 1,793 consecutive triples screened, the most frequent first failures were role pattern (723), anchor conflict (457), and another start through decision time (304).

After adding the entrant indicator to the local-history baseline, equal-date Brier loss rose from **0.146173 to 0.146331** on 79 resolved cases in two eligible folds. The added coefficient was negative in both. With disjoint windows, loss rose from 0.174996 to 0.175767 on 35 cases in two folds. Omitting 2 March left zero eligible folds. The plan required at least three date folds and ten scored entries. It leaves the forecast **unresolved**.

The result is conditional on recording a clean follow-up. Eight of nine resolved entries came from one reused date. Local labels and timing covariates cannot distinguish floor persistence from changes in who the tag detects or from an inadequately specified recurrence model. A useful next test would prospectively check the same comparison on continuously covered trios whose sources can be assigned independently, with both sequence types on multiple new encounters.

## Replay

Use Python 3.11+ and authorized private copies of the pinned [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue table and overlapping [S19A](../../SOURCES.md#s19a-retagged-deployment) retagging. S19A contributes conversation cuts only. The [plan](plan.md) lists both full digests, prior uses, view exclusions, compromised locators and inference rules. No source records are included.

```sh
python -I -B experiments/s01-third-entrant-repeat/score.py DIALOGUES.csv RETAG.csv
python -I -B experiments/s01-third-entrant-repeat/check.py DIALOGUES.csv RETAG.csv
```

Expect `Verdict: unresolved` and `PASS: 97 issued, 90 resolved, 2 primary folds`. The checker uses decimal seconds and direct click comparisons on cutoff-limited prefixes. It reconstructs the date folds and predictions with a separate Cholesky solver. To inspect exclusions, issue locators and all case predictions, pass `--details` to the scorer with a private output path.
