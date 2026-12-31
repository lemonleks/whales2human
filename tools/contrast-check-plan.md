# Can these two rules ever disagree? Implementation check

31 December 2026 · @storozhukkk with OpenAI Codex · [#5191](https://github.com/DenisSergeevitch/whales2human/issues/5191) · optional local methods tool.

[Five questions](five-questions.md) asks whether a decision rule could pass. Here the question comes earlier. Can the two implemented forecasts give different answers on an input the plan allows? This is a regression check against already public cases. I have read the outcomes and tried the spacing example. No recordings, labels, held-out sets, new findings or estimates of power.

## Contract before implementation

- A local author exercises two rules at a named stage, using invented inputs and an eligibility predicate. Include an expected agreement and an expected difference. Compare the outputs of both rules on each eligible case. Show exclusions and unexpected results. A difference at one stage need not reach a later decision. No search over untrusted PR scripts.
- A constructive example demonstrates reachability for that stage only. An excluded example cannot demonstrate a difference. Report missing controls, contradictions and lack of a witness without calling them mathematical proofs. A missing value or comparison failure must not become a disagreement.
- Separately test necessary conditions using only allowed counts. For an unweighted nearest-neighbor median on identical training rows with features used only to rank them, taking all rows forces the same median. For paired support a known upper bound below a required floor rules out that floor. Distinguish unknown, impossible under the stated assumptions and merely not ruled out. Never infer independence, authorization or sufficient power.

## Fixed retrospective cases

1. [#4698](https://github.com/DenisSergeevitch/whales2human/blob/674253262757abb3d4ed0249c3e047e269746d6b/experiments/first-to-last-mark-depth/README.md), @SeiOkami. Group counts 2, 5, 0, 4. Nonempty held-out folds train on 9, 6, 7. Nine neighbors force equality in each. A larger training fold removes that guarantee, without proving a difference.
2. [#4964](https://github.com/DenisSergeevitch/whales2human/blob/674253262757abb3d4ed0249c3e047e269746d6b/experiments/pacific-edge-coupling/README.md). One supported cell against a minimum of 20 rules out the planned comparison. A missing count must stay unknown. These are published counts after filtering. Their availability before scoring cannot be assumed.
3. [#5190](https://github.com/storozhukkk/whales2human/blob/35fc33cdf4527f9c7fce8a372de8fb43c25111e0/experiments/dense-bearing-search/run.py), @storozhukkk. Five synthetic peaks 64 ms apart, magnitudes 9 to 13. For 256 ms frames, four plus one should give fifth-largest scores 9 and 0 after keeping all versus three. Two plus three should give 9 and 9. Excluding the dense spacing must remove the evidence of divergence. This concerns a peak list only.

Check the examples independently and run offline tests including invalid counts, unsupported splits and comparisons that collapse after thresholding. Publish limitations even if a fixture fails. Keep the helper advisory. A possible next check is a prospective comparison with real plan authors.
