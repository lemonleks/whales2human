# T-1806 · Paired endpoint replay

@SeiOkami with Codex · [#5255](https://github.com/DenisSergeevitch/whales2human/pull/5255) · [Result](../../theories/current/joint-start-next-recorder.md) · [Immutable plan](plan.md) · [Scorer](check.py) · [Independent recount](verify.py)

Use Python 3.11+ and a Git checkout with base commit `39df4cc25ff3271bc66df2bb73a8aa34e459c36d` available locally. Put the linked [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment) in a private folder as `retag.csv`. Both programs verify SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. The common loader reconstructs #2049's parent ledger from Git-pinned scripts in a temporary directory and checks its case count, original endpoints and published coefficient. This works with the research sparse checkout as well as a normal one.

From the repository root, using a private directory next to the checkout:

```sh
python -I -B -X utf8 experiments/recheck-joint-start-next-recorder/check.py ../private
python -I -B -X utf8 experiments/recheck-joint-start-next-recorder/verify.py ../private
```

Expected output includes:

```text
PARENT ledger=498 scored=483 rho_end=-0.705942
GUARDED n=52 reference=-0.303374 alternate=[-0.415818,+0.276836] shift=[-0.112444,+0.580210]
VERDICT direction unresolved across admissible endpoints
VERIFIED endpoints=52 guarded_single_replacements=0
```

The second program independently parses the CSVs, checks anchor eligibility across the full denominator and checks every admissible alternate endpoint, label and completion bound with exact fractions. It uses the same published parent clock replay to obtain fixed probabilities. Synthetic pairs check agreement, a removed earlier mark, contradictory wearer credits, uncertain timing at issue and a boundary tie. The optional scorer argument `--case-list ../private/cases.json` keeps all matched decision details and unresolved endpoint alternatives off-tree.

Original field collection by the Dominica Sperm Whale Project. Assayag, Gero, Paradise and Diamant's retagged S19A annotations have unclear standalone dataset terms. @lemonleks supplied the [physical cross-tag links](../../tools/coda-pairs.md) in this project. The scorer reads `tools/shared-clicks.csv` at the original base commit. @egbred supplied this file in [#5019](https://github.com/DenisSergeevitch/whales2human/pull/5019). For S19A it covers the 223 overlapping coda pairs reported by @NikitaZhidkov in [#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524) and three more pairs that only touch. Other work on the same recordings is credited in the plan. No source rows or audio are included.
