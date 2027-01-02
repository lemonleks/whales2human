# T-4219 · Stronger shortening picked eight corrections, all worse

A coda is a short series of clicks. When its final gap was much shorter than its first, we predicted that the other tagged whale would move an extra metre vertically toward the depth of the presumed caller. **All eight changes to the forecast increased error.** They came from one credited tag within 27.8 seconds on one day.

2027-01-01 · @AlexandrYZ with OpenAI Codex · [#5564](https://github.com/DenisSergeevitch/whales2human/pull/5564) · [Frozen plan](https://github.com/AlexandrYZ/whales2human/blob/14b941db0c6115e4a6d273f52dbef8275b93f30d/experiments/graded-tempo/plan.md) · [Failed prediction](../../theories/failed/graded-tempo.md) · [Movement and hunting guide](../../theories/current/listener-summary.md)

## Predictions on a different date

In [#5419](../paired-bend/README.md), 56 of 57 codas had a shorter final gap. Using only the direction of change gave nearly the same forecast as always correcting toward the caller. We asked whether **how much** the gap shortened helps decide when to correct. Earlier work [predicted the pair's minute-scale approach](../pre-coda-closure/README.md) from motion alone.

At the listed coda end, extend the other wearer's last ten seconds of depth change for ten seconds more. Learn a cutoff for proportional shortening on the other two dates. At or above that cutoff, shift this projection one metre toward the credited tag's current depth. Floor predicted depths at zero. Compare with projecting the last five seconds of motion twice. All entries below are mean absolute errors in metres, smaller is better. Dates have equal weight in the last row.

| Test date | Calls | Adjusted | With cutoff | Last 10 s | Last 5 s | Always toward | Shifted gaps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 1 | 0 | 0.685 | 0.685 | 0.845 | 1.685 | 0.685 |
| 2014-04-24 | 17 | 0 | 1.750 | 1.750 | 1.581 | 1.760 | 1.750 |
| 2015-04-10 | 39 | 8 | 1.092 | 0.889 | 0.718 | 1.306 | 0.889 |
| Equal dates | 57 | 8 | **1.175** | **1.108** | **1.048** | 1.584 | 1.108 |

Training on 2014 selected a 52.99% cutoff. The other two training sets chose never to correct. Line 2872 lost the full metre, and even the smallest loss, line 2885, was 0.935 m. The remaining 49 forecasts matched ten-second travel. The cutoff improved on the old 1.620 m direction rule. It lost to both movement forecasts. Choosing between travel and always correcting on training dates chose travel in every fold. Moving the shortening values half a cycle within date, credited tag and depth order changed 54 inputs and left all forecasts at travel. This control preserves some local structure and cannot remove shared dive phase.

[All rows, cuts and omissions](score.txt) give signed differences in absolute error. A positive difference means the correction or forecast did worse. Omitting one test date at a time without refitting left the excess over recent motion between 0.004 and 0.271 m. Without 10 April the rule never acted. One call on 16 April gets a third of the date-weighted score. There are only three reused dates and strongly overlapping histories. The omissions show sensitivity, with no population interval implied.

## Could a smaller step rescue it?

Even granting hindsight, any common correction from zero to one metre toward the caller that increases or stays level with proportional shortening, and is zero without shortening, has mean error **at least 1.096 m** here, to three decimals. Recent motion alone gave 1.048 m. This comparison concerns corrections to the ten-second projection. A different baseline or a rule that can move away lies outside it.

| Refit sample | Calls | Adjusted / worse | With cutoff | Last 10 s | Last 5 s | Optimistic lower bound |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 57 | 8 / 8 | 1.175 | 1.108 | 1.048 | 1.096 |
| Ends spaced ≥21 s | 19 | 2 / 2 | 1.370 | 1.303 | 1.125 | 1.206 |
| Remove flagged shared clicks | 51 | 5 / 5 | 1.189 | 1.139 | 1.079 | 1.113 |

For a correction of h metres, the forecast can move at most h from uncorrected travel and at most 1−h from the full step, even with clipping. So its absolute error is at least the largest of zero, travel error minus h and full-step error minus (1−h). [The scorer](score.py) minimizes this optimistic loss over ordered step sizes. [A second calculation](check.py) starts at travel and integrates the most favorable slope at each height. Only a suffix of the calls ordered from weak to strong shortening can receive that much correction. Even allowing a fresh suffix at each height gives the [same bound](check.txt). Six-decimal input rounding can change the comparison by at most 0.000001 m.

**Post hoc concentration check.** [After scoring](influence.md), we checked the span of the changed cases and recomputed the bound after each date deletion. The eight end times span 27.767 s. Without 10 April 2015 the bound drops to 1.106 m against 1.213 m for recent motion. It then cannot exclude a gain. Removing either other date leaves the bound above recent motion. [All three results](influence.txt). This calculation cannot establish that any rule achieves the lower bound.

## What was actually measured

We reused [#5419's nominal errors](../paired-bend/result.txt), independently checked there against pressure. Of 194 Focal credits, 192 survived the mask and duplicate screen, 125 mapped, 98 had both records and full wear, 59 met the depth screen and 57 met the separation screen. All 57 joined, with no additional failures. The [plan](plan.md) lists clocks, wear, input hashes and exclusions. [#5439](https://github.com/DenisSergeevitch/whales2human/pull/5439) showed that an earlier clock swaps one row even when the count stays fixed. This bound applies only at nominal alignment. No per-case shifted-clock errors were used.

Two tags measure separate paths. The Focal label may reflect loudness. Neither source identity nor sound arrival at the other whale is established. Prior turns, earlier calls or the shared dive could account for this short run. The target is vertical depth, irrespective of horizontal distance. The failed forecast cannot show whether a whale heard or acted on a call. A useful new test needs synchronized tags, independent caller and arrival checks, and distinct bouts with varied shortening at comparable prior motion and dive phase.

## Replay

The Dominica Sperm Whale Project collected these observations. Use Assayag, Gero, Paradise and Diamant's 2026 [S19A](../../SOURCES.md#s19a-retagged-deployment) reannotation, commit aab40e2, separate terms unclear, link only. [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al. 2024 v2 (CC BY 4.0) and @sergey-nechaev's [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) exclusions enter via @TeaOwl's #5419 using @SeiOkami's [screens](../deep-coda-gap-attribution/README.md) on @a-sido's [pairs](../companion-depth-other-pairs/README.md). Shared marks come from [@egbred's table](../../tools/shared-clicks.csv). The pressure archive returned error responses during this study. No raw pressure reconstruction is claimed.

From repository root, Python 3.11+ standard library, tested on 3.12.13. Keep the CSV outside the checkout. No manual selections.

```sh
set -eu
D=$(mktemp -d)
S=experiments/graded-tempo
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/calls.csv"
for script in score check influence; do
  python3 -IB "$S/$script.py" "$D/calls.csv" > "$D/$script.txt"
  diff -u "$S/$script.txt" "$D/$script.txt"
done
```

Expect three empty diffs. The checker reparses gaps as decimals, sweeps training ratios in reverse strength order from strongest to weakest, and recounts the selected lines and excess error in integer micrometres. It shares the scorer's panel membership. Synthetic checks include a win, a tied choice, an unchanged decision under changed test losses and a no-step case.
