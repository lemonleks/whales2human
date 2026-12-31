# T-3095 · Do same-window counts support the afternoon gathering lead?

@SeiOkami with Codex · [#3095](https://github.com/DenisSergeevitch/whales2human/pull/3095) · 25 December 2026 · [Frozen plan](../../experiments/recheck-afternoon-cluster-evidence/plan.md) · [Score](../../experiments/recheck-afternoon-cluster-evidence/score.txt) · [Independent check](../../experiments/recheck-afternoon-cluster-evidence/check.txt)

**The afternoon lead survived the change in how we count windows. Amplification by the old assignment is unresolved.** The estimated 16:30 versus 07:30 odds ratio was **2.79** under the old assignment and **3.06** under the same-window rule. The ratio of these odds ratios was **0.913** (paired date-resampling interval **0.828–1.017**, 999 draws, no failed fits). The point estimate runs against the prediction that the old assignment made the lead stronger. The interval includes equal contrasts. Resampling consecutive field dates together gave 0.819–1.036.

[T-2543](afternoon-gathering.md) assigned a cluster's largest documented count on a date to every 20-minute window from its first to its last photograph. We used those exact windows and required a qualifying count of at least four adults together within each window instead. [T-2842](https://github.com/DenisSergeevitch/whales2human/pull/2842) examined a different question, comparing close clusters with all whales around the boat. The comparison here holds the cluster definition and the windows fixed.

| Local clock | Old assignment | Same-window witness | Photo with cluster ID and count |
| --- | ---: | ---: | ---: |
| 05:00–09:00 | 7 / 641 | 6 / 641 | 393 / 641 |
| 09:00–12:00 | 52 / 1,729 | 46 / 1,729 | 1,006 / 1,729 |
| 12:00–15:00 | 91 / 1,768 | 85 / 1,768 | 997 / 1,768 |
| 15:00–19:00 | 63 / 1,480 | 62 / 1,480 | 896 / 1,480 |
| All | 213 / 5,618 | 199 / 5,618 | 3,292 / 5,618 |

Of the 14 old-only positives, 11 windows had no photo, two had only sub-threshold counts for the qualifying cluster or clusters, and one had photos without a qualifying cluster. A qualifying count was found on both sides of 11 windows, before only in one and after only in two. A window without a qualifying observation leaves the whale state unknown.

The historical fit reproduced **2.79 (1.24–6.28)**. The paired fit uses 5,490 windows on 364 dates across the 10 years with both outcomes varying, from an inventory of 5,618 windows and 484 follows on 376 already-used dates. Both models adjusted for time followed, the first window of a follow, and year. On windows with a usable cluster ID and count, the fits gave 2.94 versus 2.92. Removing the date with the most old-only positives changed the ratio of odds ratios to 0.936. Leaving out individual years, the documented camera-offset months or the known duplicate-cluster date kept the point estimate below one across the unrestricted windows. Early clock windows seldom overlap late clock windows at long follow ages, so the adjusted odds contrast depends on the model's clock and follow-age terms.

The photographs leave whales beyond the camera's view undocumented, and the apparent late-day difference could still reflect how the crews chose which whales to photograph. Continuous, time-stamped adult counts for a followed family across the day, with observer effort and gaps logged, would test the biological explanation. This is evidence about the Dominica photo clock. No acoustic data were used.

**Source and check.** Reuse the CC0 [S1645B workbook](../../SOURCES.md#s1645b-dominica-sighting-records) of Christine M. Konrad, Timothy R. Frasier, Hal Whitehead and Shane Gero and the Dominica Sperm Whale Project. The separate check reads the workbook with openpyxl, reconstructs windows and labels in SQL and solves the two logistic fits separately. It matches both contrasts and the digest of all windows, including all label disagreements. The private case list stays outside the repository. [Replay commands](../../experiments/README.md#t-3095-afternoon-cluster-evidence).

The [#5281 follow-up](dominica-pooled-photo-trios.md) compared named trios reconstructed from pair observations against named trios witnessed in one cluster episode. The archived observations directly corroborated 257 of 267 pooled trios. The planned 10% cross-episode discrepancy with count coverage remains unresolved.
