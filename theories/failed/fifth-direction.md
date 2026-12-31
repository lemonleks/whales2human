# A late fifth click did not justify delaying the next voice's forecast

[T02 · Shared rhythm](../current/shared-rhythm.md) · [#5130](https://github.com/DenisSergeevitch/whales2human/pull/5130) · @Devanquish with OpenAI Codex · 30 December 2026 · [frozen plan](https://github.com/Devanquish/whales2human/blob/c905c52f18ea9c478e97ec5822dd51e2a020f2a7/experiments/fifth-direction/plan.md)

At the fourth click of B, we already know how fast B started and whether the preceding voice A reached its fifth click earlier or later than expected. Would moving B's forecast in the same direction help? **The correction increased mean absolute error on 12 of 13 dates.** Even on the one favorable date, using an older call from A did slightly better.

[#2367](fifth-uncertainty.md) asked about uncertainty on these same dates. [#4991](w03-delay.md) tested exact copying in three selected switches. Here we shift the predicted time according to how much A missed its own expected pace, with no requirement that either call ended at five or changed rhythm.

## What was predictable

For each opening find 24 calls on training dates with similar first three intervals. Predict the fourth interval from their median in log seconds. Adjust B's prediction by half the log error of B's previous completed five-click prefix. This is the own-history baseline. Add half the log error of A's current fifth click (live) or A's earlier fifth click (stale). Both histories end before A starts. The stale comparison preserves the same pair of roles and excerpt while breaking the link to the current cue. Repeat simply carries B's third interval forward.

Mean absolute errors in ms, averaging dates equally. Development holds out each date in turn. Later uses all seven development dates as its library. Both panels have been examined in earlier studies.

| Panel | Pairs | Own | Live | Stale | Repeat |
|---|---:|---:|---:|---:|---:|
| Development | 742 | 10.904 | 13.210 | 13.135 | 15.197 |
| Later | 193 | 5.895 | 7.573 | 7.363 | 13.076 |

The live correction beat simple repetition on average. It failed the planned 1 ms gain over both stronger alternatives in both panels. Omitting any one evaluation date with fits fixed left live worse than own by 1.646–2.763 ms and 1.382–1.890 ms respectively. Savings against stale ranged from −0.431 to +0.119 and −0.487 to +0.252 ms. These are sensitivity ranges, not confidence intervals. The largest date, March 2, supplied 367 pairs, with shared histories. Individual pairs are dependent.

| Date | Tag | Scored | Missing B5 | Own | Live | Stale | Repeat |
|---|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 106a | 13 | 5 | 3.7956 | 5.7629 | 5.8149 | 6.3856 |
| 2014-04-24 | 114b | 22 | 0 | 11.6701 | 17.9359 | 16.6982 | 19.4362 |
| 2014-04-29 | 119a | 6 | 0 | 10.1051 | 12.2290 | 14.2940 | 11.8472 |
| 2015-03-02 | 061b | 367 | 101 | 15.8860 | 17.8125 | 17.1657 | 21.5964 |
| 2015-03-19 | 078a | 67 | 2 | 13.2303 | 12.7895 | 12.7347 | 18.0831 |
| 2015-03-26 | 085a | 176 | 0 | 11.9094 | 15.0241 | 15.1021 | 16.7990 |
| 2015-03-31 | 090a | 91 | 0 | 9.7310 | 10.9129 | 10.1343 | 12.2316 |
| 2015-04-01 | 091b | 47 | 0 | 7.7069 | 10.8620 | 9.7137 | 9.0217 |
| 2015-04-07 | 097a | 11 | 0 | 3.2853 | 4.3928 | 4.5422 | 8.7112 |
| 2015-04-10 | 100b | 73 | 1 | 7.9077 | 9.9591 | 10.6825 | 16.6325 |
| 2016-04-24 | 115b | 4 | 0 | 6.1380 | 8.4607 | 5.9417 | 8.0044 |
| 2016-05-12 | 133b | 46 | 0 | 6.2768 | 6.8926 | 8.0689 | 19.3239 |
| 2016-05-13 | 134a | 12 | 1 | 4.0538 | 4.8683 | 5.2271 | 16.7625 |

For instance, on April 1 the positive correction helped at lines 2741/2742 (3.8485 to 2.6909 ms) but at 2822/2823 increased error from 45.5248 to 74.2588 ms. Retire this half adjustment. A smaller effect, shared repertoire or different response remains possible. Next compare signed deviations with within-bout shifts on new synchronized recordings where independently localized callers, pre-cue movement and direct arrival times are available.

## Coverage and checks

Of 3,840 dialogue rows, 757 belonged to omitted tags. Of 3,083 retained, 143 started excerpts, 1,200 failed start or role rules, 244 failed prefix checks, 209 had insufficient lead, 75 had conflicting marks and 167 lacked history. Of the 1,045 decisions, 30/413 with nonnegative and 80/632 with negative A error lacked a usable B5. This is conditional timing. Missing marks cannot establish silence. The difference in coverage could select different calls.

A5 had to lead B4 by at least 50 ms on one recorder. With 54 ms lead and cross-mark separation above 6 instead of 2 ms, 920 pairs remained. Own versus live errors were 10.957 vs 13.250 and 5.922 vs 7.588 ms. This stresses eligibility only. It cannot establish when a cue reached B. Shared marks, echoes, truncation and retrospective labels can still matter. The local roles do not verify two animals, attachment or hearing.

## Replay

[Sharma et al. (2024), Project CETI and Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues) supplied the curated dialogues from DSWP fieldwork and annotation. No standalone dataset license found. Fetch the original outside the tree. The [plan](../../experiments/fifth-direction/plan.md) gives the checksum, exclusions, split and all thresholds. All views including S19A stay on their dates. No new data or tuning.

From repository root using Python 3.11 and curl

```sh
curl -fL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o ../s.csv
python3 -I experiments/fifth-direction/run.py ../s.csv > ../scores.txt
python3 -I experiments/fifth-direction/check.py ../s.csv ../scores.txt
```

[Run](../../experiments/fifth-direction/run.py) prints all scored pairs as tag, A and B lines, prior A and B lines, sign and four absolute errors in table order. Header is line 1. Removing future marks and inserting a fifth at the cutoff changed zero issued predictions. After scoring, isolating all evaluation features to the supplied mark lists gave byte-identical output. [Recount](../../experiments/fifth-direction/check.py) uses decimal clocks, a separate predecessor search and geometric means. It matched all 935 pairs and histories and checked one own/live/stale triple on each of 13 dates. Codex designed, implemented and checked both calculations. This checks arithmetic on the same recordings.
