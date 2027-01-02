# M28 | Directional error after serial selection

@eugeneasib with OpenAI Codex. Codex acted as C1 researcher, implemented the exact grid and a separate arithmetic check, and drafted the report. This is an exploratory retrospective audit. The supplied local plan.md is unchanged. No public preregistration is claimed.

## Provenance and use

The closest work is [T-2695](https://github.com/DenisSergeevitch/whales2human/pull/2695) by @weals-theater with OpenAI Codex. We share its synthetic matched-block law, thresholds, zero-arm rule and three null anchors. The prior selection audit reported a rate ratio of 0.50 for adjacent selection versus 1 for independent separated windows. Serial selection gave 2/3 or 2 even with disjoint windows. The independent-record follow-up still allowed a shared cause. The task already disclosed 68.75% directional error at N=96 and absolute rho 0.50. The supplied output also gave 0.00656867915 per direction at zero and 0.687527309 in the favored direction at either endpoint. M28 adds 18 interior nonzero points and a second enumeration. There was no change to the hypothesis, grid, cutoffs or acceptance rule.

The project README identifies MIT terms for original project work. Preserve applicable copyright and license notices on reuse. External materials retain their own terms. No external dataset, recording, or S-series input is used. S08, S19A/S06 and 2018 S04 are exclusions in the T-2695 source note, not inputs or permissions. No field access or publication is implied.

## Rebuild the input tree

Use DenisSergeevitch/whales2human at commit a51690aabe843a498875925174fefc6266130ea3. Place this bundle as experiments/w2h50-m28/ and its sibling inputs at experiments/inputs/. For each linked path below, copy the exact file bytes from a byte-preserving archive of that revision to experiments/inputs/public/ followed by the same repository-relative path. Create parent directories as needed. Alternatively decode the base64 content of the corresponding GitHub REST repository git/blobs/{blob_sha} response to that destination. Preserve line endings. Neither script downloads or executes source files.

- [experiments/quiet-listener-restart/fixed.py](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/experiments/quiet-listener-restart/fixed.py) defines the law and decision. Blob 4edb1bbc292ea0475ba7ac1467f7dffdb5203c1a, 7371 bytes, SHA-256 5636d53ffd77244cc60a653bd18129c90cfc59944bfe4975223478470b210473.
- [experiments/quiet-listener-restart/fixed.txt](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/experiments/quiet-listener-restart/fixed.txt) supplies rounded anchors. Blob 267d5234c3715d0a45c69b932d3bfd3675471ce1, 4437 bytes, SHA-256 29b033872ea164969d78d9668573bf04310799fdf4b404b998e3cb108f1fe601.

## Reproduce from the repository root

Python 3.10+ standard library only, offline.

    python -I -B experiments/w2h50-m28/run.py
    python -I -B experiments/w2h50-m28/check.py

For the local delivery use bundle/ in place of experiments/w2h50-m28/. The generator writes ../results/grid.csv relative to the script directory. The read-only check verifies both hashes, parses the three null anchors, expands Bernoulli polynomials, removes empty arms by inclusion-exclusion and classifies every difference pair. It tests total mass, extreme probabilities, small samples, the independent null and equality at 5%. Success ends with W2H_OK_M28.

## Decision and scope

With 96 matched independent blocks, p=1/2 and q=(20+k)/40 for k=-10 through 10, the four counts have parameters p,q,q,q. The integer denominator is 40^384. A zero count anywhere forces abstention. For the two successive pair differences X,Y require X>=15 and X-Y>=20 for support, with both signs reversed for opposite. A nonempty undecided outcome is outside all three CSV probabilities. The CSV prints 17 significant digits from binary64 conversions. Decisions use exact fractions.

Require 21 rows, absolute error at most 0.000001 for all three probabilities at rho -0.50, 0 and +0.50, and report the first strict crossing of 5% outward on each side. The larger probability rises from 3.164657% at absolute rho 0.10 to 6.019259% at 0.15, first support at -0.15 and opposite at +0.15. Maximum anchor error is below 3e-10. This grid cannot locate a continuous cutoff or estimate dependence in encounters. It supplies no independent observation. Field scoring remains on hold.
