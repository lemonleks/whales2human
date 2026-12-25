# IPI mirror replay

[Open question and result](../../theories/current/ipi-mirror.md) · [Frozen plan](plan.md) · PR [#2641](https://github.com/DenisSergeevitch/whales2human/pull/2641)

Python 3.11+ standard library. Keep source material outside the checkout. `DATA/S19A/dswp-2014-2016-retagged-maor-2025.csv` is the pinned [S19A](../../SOURCES.md#s19a-retagged-deployment) table at revision `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.

```sh
python3 -I experiments/ipi-mirror/score.py --test
python3 -I experiments/ipi-mirror/score.py DATA --split development > experiments/ipi-mirror/results/development.json
python3 -I experiments/ipi-mirror/score.py DATA --split development --minimum-readings 6 > experiments/ipi-mirror/results/development-six.json
python3 -I experiments/ipi-mirror/score.py DATA --split later > experiments/ipi-mirror/results/later.json
python3 -I experiments/ipi-mirror/score.py DATA --split later --minimum-readings 6 > experiments/ipi-mirror/results/later-six.json
python3 -I experiments/ipi-mirror/check.py DATA --split development
python3 -I experiments/ipi-mirror/check.py DATA --split later
```

Expected primary results:

- development: 30 sequences on 2015-03-02 (28) and 2015-03-26 (2), raw I `−0.0003410701763950680`, Delta `+0.0006264914086647804`, p `.50`, `INCONCLUSIVE_UNDERPOWERED`;
- later: zero sequences, `INCONCLUSIVE_UNDERPOWERED`;
- both ≥6-reading sensitivity runs: zero sequences;
- development funnel: 314 focal triples, 238 overlap/horizon failures, one dual-credit exclusion, 45 insufficient-decoy exclusions, 30 scored;
- later funnel: 70 focal triples, 36 overlap/horizon failures, two dual-credit exclusions, 32 insufficient-decoy exclusions, zero scored.

The JSON files contain aggregates and source locators, not source coda measurements. The independent checker reconstructs the frozen rules without importing `score.py`; matching arithmetic is not biological replication. No raw CSV is included.

`development-initial.json` and `later-initial.json` preserve the first run. A post-score numerical correction canonicalizes `abs(Delta) < 1e-40` to zero, changing only the development tie tally and p from `.25` to `.50`; the score and verdict are unchanged. The independent check initially had a seconds/ms screen error and opposite tail, then agreed after correction. See [checks](checks.md).
