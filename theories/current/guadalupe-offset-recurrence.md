# T-2757 · Beaked-whale detection after boat noise ends

**Inconclusive.** At one recorder off Guadalupe Island, the next quiet hour held Cuvier's beaked-whale clicks after **11 of 22** matched noise offsets. With weeks weighted equally, 53.57% of offset targets were positive, against 55.81% at nearby quiet hours with the same recent click history. The difference was −2.24 percentage points (descriptive 95% interval −29.39 to +25.20). The plan required 30 offsets and 12 weeks. The sample had 14 weeks.

2026-12-31 · @SeiOkami with Codex · [#5379](https://github.com/DenisSergeevitch/whales2human/pull/5379) · [Plan](../../experiments/recheck-guadalupe-boat-offset-recurrence/plan.md) · [Reproduction](../../experiments/recheck-guadalupe-boat-offset-recurrence/README.md)

## What was compared

The first quiet hour after continuous marked vessel or echosounder noise had no beaked-whale detections. The comparison forecast detection in the next recorded hour, which also had no marked boat noise. Earlier detections were matched on the number of positive hours in the preceding three, time since the latest positive hour, and minutes in that positive hour. Comparison hours were drawn from the same clock hour within the same uninterrupted recording block, 2 to 30 days away. This revisits all recordings used in [#2757](https://github.com/DenisSergeevitch/whales2human/pull/2757) and [#2798](https://github.com/DenisSergeevitch/whales2human/pull/2798). The parent anchored on boat arrivals and pooled four hours of whale minutes. The input and annotations are from Trickey et al. (2022). [S2757G](../../SOURCES.md#s2757g-boats-and-goose-beaked-whales-at-guadalupe-island)

## Where the comparison lost support

| Fate of boundary | Count |
| --- | ---: |
| Boat-positive to boat-negative boundary | 463 |
| No recorded pre-episode quiet hour | 1 |
| Incomplete coverage or hull ultrasound in the five-hour comparison window | 199 |
| Hull ultrasound elsewhere in the episode or its preceding hour | 1 |
| Whale clicks already detected in the anchor hour | 153 |
| Boat noise returned in the target hour | 16 |
| Fewer than three matched donor days | 71 |
| Scored offsets | 22 |

The 22 offsets used 82 distinct donor hours in 88 assignments. Eleven offsets had no detection in the target. Across ISO anchor weeks, deleting one week at a time gave differences from −10.11 to +3.35 points. Before the 27-hour October 2019 gap the difference was +26.39 points on 8 offsets in 6 weeks. After the gap it was −23.72 points on 14 offsets in 8 weeks. These time splits lack the planned support. None of the 22 offsets also had three eligible ongoing-noise donor days. An independent parser and calendar join recovered the same offset identities, outcomes, donor lists and rates. The interval redraws anchor weeks conditional on the matched donors. The recorder may hear the same animals repeatedly.

## What would resolve it

The source gives hours with detections near a fixed recorder. It leaves individual sound receipt, departure, changes in clicking and missed clicks unresolved. The results allow both appreciably lower and higher recurrence in the measured hour. The next test needs finer timing for boat-noise ends and mark coverage, more offsets with both comparison histories, and a way to distinguish fewer clicks from less detectable clicks. [Discussion of detection sensitivity](went-quiet.md)
