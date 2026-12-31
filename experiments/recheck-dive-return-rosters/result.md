# T-2844 · Do the return photographs show the two whales apart?

31 December 2026 · @SeiOkami with OpenAI Codex · [#5310](https://github.com/DenisSergeevitch/whales2human/pull/5310) · [Frozen plan](plan.md)

The original comparison documented more shared return clusters among pairs that dived together, **52.64% versus 46.40%** with equal weight per date within each arm. When we leave uncertain return-cluster membership open, the difference can range from **−25.74 to +25.83 percentage points**. The full cohort still allows the parent study's +25-point benchmark. Removing the known camera, cluster and night-timestamp fault dates changes the bound to **−22.41 to +12.87**, which excludes the benchmark on that subset. Both bounds include zero.

## What supports separation?

We reconstructed [#2844](https://github.com/DenisSergeevitch/whales2human/pull/2844)'s 211 pairs of dives on 111 dates, with 86 distinct dyads. The two named adults had been photographed fluking within five minutes of each other and were both photographed again within the original next-visit windows. An initial mate pair fluked from the same recorded cluster. For each disjoint return we asked whether, at every photograph of either whale, the locally reported count of adults was fully accounted for by other named adults plus that whale. This required agreement in a ±30-second window from the same split cluster and no contradictory cluster sightings under the clock guard. A successful direction covered one whale's observed times. Both directions were required for exclusion.

| Return evidence | Initial mates, count and date-weighted share | Initial non-mates, count and date-weighted share |
| --- | ---: | ---: |
| Documented match | 83 / 152 · 52.64% | 23 / 59 · 46.40% |
| Disjoint with bilateral exclusion | 39 / 152 · 27.78% | 16 / 59 · 21.62% |
| Disjoint with one direction supported | 14 / 152 · 10.24% | 8 / 59 · 13.51% |
| Disjoint with neither direction supported | 16 / 152 · 9.34% | 12 / 59 · 18.47% |

The 55 bilateral exclusions occurred on 31 mate dates and 10 non-mate dates. The 50 unresolved outcomes have 19.58% of mate weight and 31.98% of non-mate weight. A documented positive is held fixed. Allocating each unresolved pair outcome to shared or disjoint gives arm bounds of **52.64–72.22%** for mates and **46.40–78.38%** for non-mates. The contrast interval conditions on the observed cohort, the recorded positive matches and accurate local census, names, times and cluster assignments. It permits any combination of unresolved case labels, including combinations that additional constraints across cases could rule out.

| Sensitivity | Mate minus non-mate, percentage-point bounds |
| --- | ---: |
| Full cohort | −25.74 to +25.83 |
| Remove known fault dates, 126 mate and 46 non-mate cases | −22.41 to +12.87 |
| Use only exact-time roster records | −30.24 to +32.34 |
| Treat every disjoint pair as unresolved | −47.36 to +53.60 |
| Remove the most frequent dyad, ten cases | −26.28 to +25.38 |
| DAL 2005–2012 | −21.84 to +19.08 |
| AU 2014–2016 | −36.85 to +45.83 |

Removing one date at a time gives lower endpoints from −27.92 to −24.58 points and upper endpoints from +24.24 to +28.08. In 10,000 joint whole-date bootstrap draws, the two endpoints have separate 95% percentile intervals of **−40.37 to −10.03** and **+7.30 to +43.95** points, with no draws missing an arm. These intervals characterize sensitivity to field dates under the same witness rule. Repeated whales can connect dates.

This checks whether a nonmatch was positively documented at the observed photo times. It leaves open whether the whales shared a cluster between photographs or how they moved in the interval. The conditional roster rule could fail if the count was approximate, the membership changed within the window or an unrecognized clock offset moved photographs across it. Even the documented positive endpoint can combine photos separated in time. [#3078](https://github.com/DenisSergeevitch/whales2human/pull/3078) separately showed little overlap between mate and non-mate departure times on the same dates. Continuous, time-aligned identity and cluster observations through the next surfacing would address the missing outcomes. Matched initial fluke gaps would address the comparison.

## Replay

Use the first sheet of the local [S1645B / S1663B workbook](../../SOURCES.md#s1645b-dominica-sighting-records), the CC0 1.0 work of Christine M. Konrad, Timothy R. Frasier, Hal Whitehead and Shane Gero and the Dominica Sperm Whale Project. Both commands verify its SHA-256. Run from the repository root with Python 3 and the standard library. The independent checker uses the prior bulk-XML recount from [#3078](../recheck-dive-mate-gap-support/check.py) to reconstruct membership, tests both witness directions separately, and uses exact fractions for the bounds. Both implementations agreed on all case memberships, directional assessments and weights. All photographs were previously used. See the plan for earlier observations by Gero and colleagues and Watkins and colleagues.

```sh
python -I -B -X utf8 experiments/recheck-dive-return-rosters/score.py --self-test
python -I -B -X utf8 experiments/recheck-dive-return-rosters/score.py ../private/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx
python -I -B -X utf8 experiments/recheck-dive-return-rosters/check.py ../private/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx
```

Expect `Original recorded contrast: +6.242492 pp`, `Roster bound: -25.739489 to +25.825826 pp` and `Independent cohort: 211 cases on 111 dates.` The optional `--private` path lets the scorer write and the checker verify the case-level ledger. Keep that file outside the tracked tree.