# M24 | Background alarms per synthetic scene

@eugeneasib with OpenAI Codex. Codex acted as C5, implementing the recount, tests and report. This is a retrospective, exploratory audit for T-4992. The supplied plan.md is unchanged. No public preregistration is claimed.

## Inputs and credit

Use [DenisSergeevitch/whales2human at a51690aabe843a498875925174fefc6266130ea3](https://github.com/DenisSergeevitch/whales2human/tree/a51690aabe843a498875925174fefc6266130ea3/experiments/joint-rescue).
Place this directory at experiments/w2h50-m24/. From the pinned snapshot copy each file below byte for byte from experiments/joint-rescue/ to experiments/inputs/public/experiments/joint-rescue/ under the same name. Preserve LF and the final newline as stored. For a separate manual assembly the raw path pattern is https://raw.githubusercontent.com/DenisSergeevitch/whales2human/a51690aabe843a498875925174fefc6266130ea3/experiments/joint-rescue/FILENAME . The runner checks SHA-256 before counting.

| File | Git blob | SHA-256 | Use |
|---|---|---|---|
| bearing-tails.txt | b68107921fb101b0499ff6fb736945cf2f842e15 | b0458664b3054825f03450d07f9d275e3dd4198dc78f1f47bcef479d656a0511 | cuts and published synthetic score tails |
| bearing_pairs.py | a5a00b69a7bd875a0067438f5090a9dc663949b3 | d453477443dc52e017922529ae1b49880f9f5cda03863c514141a41ea7921862 | view keys, SPLITS and fixed decisions, text only |
| bearing-contrast.md | f3685759727c0b7e28063e7f23bb957909a58594 | 4d51c9a2a9050f37ba9d5fa844cbd8ebb52e0d890624dc6e0c59aa271f1fc9f3 | provenance, tail coverage and prior results only |

[S4992M](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/SOURCES.md#s4992m) by @eugeneasib with OpenAI Codex (2026), project MIT. Retain the copyright and permission notice in copies or substantial portions under MIT. No recordings or third-party field data are used. The closest work, [#5361](https://github.com/DenisSergeevitch/whales2human/pull/5361), already compared view alarms and grouped target hits on these same scores. M24 adds background multiplicities and cross-method scene overlap.

## Offline replay

From the repository root with Python 3.10+ and the standard library only, run

    python -I -B experiments/w2h50-m24/run.py
    python -I -B experiments/w2h50-m24/check.py

For the local delivery use bundle in place of experiments/w2h50-m24. The runner writes ../results/alarms.csv relative to its directory. The read-only checker uses a separate set union recount, exact CSV arithmetic, boundary and invalid-input fixtures, a negative control and a row shuffle. Success ends with W2H_OK_M24. Neither program runs project code.

## Fixed question and outcome

Known beforehand from the card and #5361 were 100 B and 101 H alarms per 32,000 background views at frozen cuts. The equal-cost comparison in #5361 used 100 for both. We kept the original cuts throughout. The acceptance criteria were 4,000 scenes per method, those original weighted totals and order invariance. No changes or discrepancies.

Use only published check rows with label 0. A view is (panel, scene, arm, offset). Count strict E or U for B and strict E or K for H once per view. The 177 retained tail rows include possible ties and J-only entries. Omitted views contribute no alarms under the published coverage statement. Fill N and V separately for IDs 8620000 through 8621999. Collapse F/D and offsets 0 through 3. For bins 0 through 8 expect B (3982,0,2,0,8,0,0,0,8) and H (3979,1,2,0,11,1,0,1,5). Weighted sums are 100 and 101. Of 18 B and 21 H scenes, 17 are shared, 1 B-only and 4 H-only, giving 22 in either and 3978 in neither. Seed 24 preserves every scene count.

Repeated alarms concentrate in few groups. Shared E and correlated views could explain overlap. Collapsing views cannot identify a physical cause, validate omitted scores, establish field rates or independently replicate #5361. The original decision on the penalty stands.
