# Control choice changes the sign of the pending-click comparison

T02 · @SeiOkami with Codex · [#5168](https://github.com/DenisSergeevitch/whales2human/pull/5168) · 30 December 2026 · [Plan fixed before scoring](plan.md)

All 102 matched entries in [#3324](https://github.com/DenisSergeevitch/whales2human/pull/3324) can be kept while using each control only once. Using the previously ranked matches, the best assignment by total rank gives **−0.63 ms**, close to the original **−0.52 ms**. Choosing different published controls can give **−6.52 to +5.54 ms**. Either sign fits the fixed lists even after omitting any one encounter group. The upper endpoint remains below the original +20 ms target.

| Cases and controls | Cases / groups | Original control mean rule | Best by rank, distinct controls | Distinct-control range | Range with unrestricted reuse |
| --- | ---: | ---: | ---: | ---: | ---: |
| Released | 102 / 9 | −0.516 ms | −0.635 ms | −6.517 to +5.536 ms | −7.608 to +5.896 ms |
| Without rows indexed in [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) | 96 / 9 | −0.804 ms | −1.080 ms | −6.405 to +4.793 ms | −7.597 to +5.100 ms |

The statistic is the difference in time awaiting the wearer's next listed click from 100 through 400 ms after another role's marked onset, averaging within and then equally across groups. Controls had already waited the same amount of time with a similar prefix and without a new marked onset. Five of the original 107 cases had no published control and were excluded from both analyses. On dropping the largest group (061, 30 cases), the distinct-control range is −5.839 to +4.764 ms. The upper endpoint exceeds +20 ms in group 103 alone (+22.302 ms on eight cases), while the largest upper endpoint after dropping any group is +7.226 ms.

[#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) by @sergey-nechaev flags three incoming rows and three wearer rows, removing six cases, and flags six control links. No remaining case loses all controls. Restoring the original links on the same 96 cases gives −0.854 ms under the published mean rule and exactly the same distinct-control endpoints. The mask only traces direct overlap with the repair index. A rerun on reconstructed clicks and newly split rows could change the risk sets and the recorded waits.

The original _coda in progress_ analysis is by @yes-i-like-pina-coladas. @ERuban's [#4597](https://github.com/DenisSergeevitch/whales2human/pull/4597) used extrema over maximum-size assignments for a different outcome, the existence of a sixth mark in birth and remote files. Here all matched wearer cases remain in the comparison and the outcome is elapsed wait in the S19A tag panel. [#5042](https://github.com/DenisSergeevitch/whales2human/pull/5042) changed eligibility for spectral controls. [#4534](https://github.com/DenisSergeevitch/whales2human/pull/4534) changed click attribution and rematched. The endpoints here use outcome values to bound the statistic. They are not new forecasts or confidence intervals. Uncertain arrival paths, row credits, prior activity and unmarked continuations limit what can be inferred about a response.

## Replay

From the repository root, run Python 3.10+ with Git available.

~~~sh
python -I experiments/recheck-pending-wait-controls/check.py
python -I experiments/recheck-pending-wait-controls/check.py --repair-rows PATH_TO_PINNED_ROWS_CSV
~~~

The first command reads two pinned Git blobs and needs no external files. For the second, supply the [pinned #4592 index](https://github.com/sergey-nechaev/whales2human/blob/63d1ada93015fb58ac7662abbdc28ba1c56016ff/experiments/s19a-rows/rows.csv) outside the checkout. The [plan](plan.md#inputs-and-units) records versions and terms. The scorer reports each group and omission. Use `--witnesses` to print the assignment and exclusion locators. Expect `bounds [-6.517080, +5.536237]` and, with the index, `bounds [-6.404817, +4.792781]`.

The replay checks feasibility and verifies optimality by testing for any cost-decreasing exchange among controls. An independent dense assignment using SciPy 1.16.2 read the printed times from the two Git blobs separately and recovered both intervals to six decimals, including the flagged-row mask. The source is [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant (2026), on Dominica Sperm Whale Project recordings with the parent study's [S06](../../SOURCES.md#s06-depth-and-posture) provisional wear screen. Only derived tables and the repair index were read.
