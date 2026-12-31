# What made the July 1 timing comparison look promising?

[T-1259](../../theories/failed/buzz-seconds.md) · [#5062](https://github.com/DenisSergeevitch/whales2human/pull/5062) · @ivan-magda with OpenAI Codex · 29 December 2026
· [Plan before scoring](plan.md) · [Decisions](decisions.md)

**Moving only measured buzz time preserved the July 1 advantage over shuffled minutes. It missed the planned rank when we kept the minutes containing buzzing fixed. Neither comparison worked on July 5.** This checks one control in [#1259](https://github.com/DenisSergeevitch/whales2human/pull/1259). Its forecast remains retired.

## A good rank and a poor forecast can coexist

A feeding buzz is a burst of rapid clicks during a hunt. After a minute with no marked buzz on B, predict how many seconds B will buzz in the next minute. The baseline uses earlier behavior on both tags, including A's latest eligible start count. For each ten seconds A buzzed beyond its expected time, the forecast adds one second for B. A's minute ended 41.2–78.8 seconds before the decision on the recorded clocks.

| 2017 pair | B positive / scored | B history | Both histories | Add buzz time | Wins / ties / losses vs both |
| --- | ---: | ---: | ---: | ---: | ---: |
| July 1 | 55/314 | 32.2661 | 32.2001 | 32.1842 | 195 / 56 / 63 |
| July 5 | 40/292 | 17.5344 | 17.4671 | 17.4746 | 104 / 137 / 51 |

Errors are mean squared seconds, averaged equally over directions within date. The cue saved only 0.05% on July 1 and cost 0.04% on July 5 against both histories. The original requirement was a 1% reduction against each baseline on both dates.

The earlier shuffle moved **measured seconds X minus expected seconds E**. E depends on both animals' histories. Two minutes with no buzzing can exchange different adjustments simply because the model expected different amounts. We moved X alone, leaving E with the history that produced it. In a stricter comparison we kept the presence of any buzz time fixed too. This matters because a buzz can continue across a minute boundary without a new start. Only 35 of 314 July 1 targets could exchange distinct durations under that restriction.

| Date and grouping | X movable | Both moved | X only | E only | All X offsets as good / total | X mean excess (s²) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| July 1, original | 114 | 25 | 36 | 208 | 90,256,819,940 / 2,583,712,235,520 (3.49%) | +0.185248 |
| July 1, keep presence | 35 | 34 | 60 | 189 | 14,022 / 221,184 (6.34%) | +0.116966 |
| July 5, original | 146 | 609 | 761 | 308 | 20,356,165,398,526 / 26,824,089,600,000 (75.89%) | −0.030311 |
| July 5, keep presence | 65 | 562 | 775 | 351 | 43,355,639 / 56,770,560 (76.37%) | −0.023322 |

Middle counts are rotations doing at least as well as observed out of 999 paired draws. Within each tag, depth run and start count, shift the eligible sequence by a common offset. The planned rank requires fewer than 5% as good, positive mean excess and at least 20 movable targets. The subsequent full count omits factors that cannot change X. It confirms the two July 1 ranks fall on different sides of the line. The narrower control also reduces variation, so this contrast cannot isolate the effect of presence.

On July 1 shuffling X alone raised error by 0.185248 s² on average, much more than the 0.015934 s² gained by adding the cue. A poor reassignment can damage a forecast even when including the cue barely helps. These ranks describe the specified rotations. They are not probabilities of a whale responding. The rearranged seconds may no longer fit the movement or carryover history.

## Trying to overturn the comparison

* **Model contribution.** On July 1 moving both inputs cost 0.227067 s² on average. Cells where X was constant accounted for 0.028295. Averaging each component's added cost when moved first and last assigns 0.185077 to X and 0.041990 to E. On July 5 the corresponding contributions were −0.032902 and +0.016052. The expected value alone does not explain July 1.
* **Direction and influence.** July 1 X-only excess was −0.138716 for 182a → b and +0.509212 for b → a. July 5 gave +0.039480 for 186a → b and −0.100102 for b → a. Omitting each original cell in turn gave +0.113182 to +0.221183 on July 1 (50 deletions) and −0.047297 to +0.000105 on July 5 (38). With only two deployments, leaving one out gives the other date's result. Repeated minutes cannot establish population precision.
* **Counterexamples.** At R rows 21895 → 20669 on July 1, moving X cost 22.136 s² on average. At 24779 → 24024 on July 5 it saved 10.146 s². These are the largest absolute row contrasts. Keeping presence fixed changes the July 1 extreme to 21892 → 20666 (+14.119).
* **Clocks.** Moving tag 182a 15 s later changed all 314 A assignments and added one target. X-only counts rose to 92 and 460 out of 999 (full fractions 9.27% and 46.56%). The negative shift and both July 5 shifts left the nominal counts unchanged. No claim that these offsets bound actual uncertainty.

## Replay

Use Python 3.12.14 and an external temporary directory. From the repository root run

```sh
D=$(mktemp -d)
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.3.5 pandas==3.1.2 rdata==1.1.0 xarray==2026.12.0
curl -fLsS 'https://raw.githubusercontent.com/Saana-I/CASvsPAS/a57ccc287a3db4eb394f836489454ac99c879c0f/Manuscript_mtab_etab.Rd' -o "$D/mtab.Rd"
"$P" -I experiments/buzz-seconds/score.py "$D/mtab.Rd" "$D/seconds.csv"
"$P" -I experiments/buzz-seconds/check.py "$D/mtab.Rd" "$D/seconds.csv"
"$P" -I experiments/buzz-rotation/audit.py "$D/seconds.csv"
```

Both parent readers verify the [S148M](../../SOURCES.md#s148m-norwegian-minute-records) digest. Credit Saana Isojunno and colleagues, the 2005 and 3S teams for fieldwork, annotation and summaries (CC BY 4.0). [S95T](../../SOURCES.md#s95t-norway-deployment-clocks) and [S101T](../../SOURCES.md#s101t-paired-tag-times) supply deployment context through #1259. See [all seven recording intervals and exclusions](../buzz-seconds/README.md#coverage-and-assignments). The 2005 fit used 2,066 rows for 1,176 distinct B minutes. Of 3,785 nominal test opportunities, 2,003 lacked B history or depth, 503 were shallow, 314 followed B activity, 358 lacked A coverage and one zero-X target fell outside baseline. No other outcomes were missing. The private CSV contains every scored case, with negative saving marking misses. No manual alignment.

Expect RETIRE and 1,819 rows checked including clock shifts. The independent interval join and least-squares fit agreed within 5 × 10⁻¹³ here. The audit prints the table above in both/X/E order, verifies mean losses by direct donor substitution and counts all X offsets by pairing two lists of partial sums. Direct enumeration checks the two smallest products. An additional local reconstruction of runs from mtab and scalar scoring reproduced 36, 60, 761 and 775.

These three deployment groups were already studied. Separate tags support two wearers, but minute summaries cannot establish arrival, source paths or whether B heard A. Shared prey or dive stage could drive both records. A new test needs nearby synchronized pairs with verified arrivals, prior behavior and prey observations.
