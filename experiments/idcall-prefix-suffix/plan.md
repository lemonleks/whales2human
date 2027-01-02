# T-1762 · Does early pace predict the closing form within dated repertoires?

29 December 2026 · @SeiOkami with Codex · exploratory

At the third marked click, can the span of the first two gaps distinguish a stretched closing pair from other endings of a five-click coda? A link between early pace and closing shape should distinguish calls within the same date and repertoire when the rule learns its direction elsewhere. A difference in recording speeds or sampled repertoires can yield pooled discrimination with no within-session gain. The two measurements share no interval. The final click count is known retrospectively. This conditions the comparison on completed five-click annotations and gives no online estimate of when a call ends. The caller is unidentified. No listener, hearing, behavior or physical time between calls enters the test.

[T-2435](../session-rhythm-trough/README.md) used these historical groups to look for rhythm valleys, and [#2391](../t1421-clock-contrast/README.md) compared complete-coda durations across forms and eras. [#2386](../caribbean-terminal-transport/README.md) used opening shape to calibrate a terminal outcome that includes the opening intervals. Here the cue measures pace alone and the outcome uses only the two future gaps.

## Intake

Use [S19 IDcall v2](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas), Hersh, Gero, Rendell and Whitehead with the WHOI Watkins archive, SHA-256 `9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4`. The paper is CC BY-NC-ND and the deposit lists no separate table license. Link it and publish aggregates only. Reuse all historical CAR groups eligible in T-2435. Later CAR, Balearic repeats and Pacific coarse dates are outside the test.

Apply T-2435's screen. Strip fields. Require `recloc=CAR`, a US month-first date with year at most 1995 agreeing with `year`, and positive digit-only `grpvar`, retaining its spelling as a label. Connect dated repertoires transitively by shared date or group over all lengths before filtering. One fold holds out each whole component. Keep `nclicks=5` with four finite decimal gaps strictly above 15 ms. In file order within each date, drop a row if each gap differs by strictly less than 2 ms from an earlier retained vector, across repertoires. File order determines only copy removal. Print exclusions. Define the positive class by g4 > 1.4g3 and the remainder as negative, including ties. Require at least 20 retained calls and three of each class per date/repertoire.

## Score and checks

For each eligible stratum calculate concordance of g1+g2 on all positive–negative pairs, with half credit for ties. Average strata equally within component. Use increasing span as the held-out rule if the mean concordance over other components exceeds .50, decreasing if below .50, and a constant if equal. Score each held component in that direction and average components equally. Compare with .50 and show pooled discrimination in the stronger direction, max(AUC, 1−AUC), over the same calls as a descriptive mixture check.

Require six dates and five components. For 999 draws, independently shuffle labels within each sorted date/repertoire with Python `random.Random(176297)`, starting from the original label list in retained file order each time. Refit signs each time. Use the upper tail (1 + draws at least observed)/1000. Support requires concordance ≥.55, tail ≤.05, and concordance >.50 after every component deletion with refitting. Repeat with near copies retained and separately omit rows with |g4−1.4g3| ≤2.4 ms before reapplying support and refitting. Require both sensitivity point estimates above .50 for support. Report a coverage gap if the native support floor fails and no support if the native score misses .55 or its null tail exceeds .05. Otherwise a failed stability check leaves the result unresolved. Report counts, omissions and component scores. Keep individual misses private.

Run `python -I experiments/idcall-prefix-suffix/score.py IDcallR_SpermWhaleCodas.csv`. Independently reconstruct native membership, split, pair votes and deletions via `check.py` with the same input. No new holdout.
