# T-2447 · Does a turn remove its own cue from the count?

26 December 2026 · @ormeilu · [#3395](https://github.com/DenisSergeevitch/whales2human/pull/3395) · [Plan before scoring](https://github.com/ormeilu/whales2human/blob/7691e2498f4a22f0383fc7b78a0c38a9c779c758/experiments/rest-interruption/plan.md) · [Movement guide](../../theories/current/listener-summary.md)

**A sustained change in pitch can erase an early mark from a count restricted to completed rests.** But selecting by earlier posture alone still found no eligible other-whale marks. There is no comparison of real responses here.

## Did any marked call reach the test?

[The original count](../../theories/current/silent-sleep.md) concerns calls marked during upright rests. Its 31 spans (31,028 s) contain none of 994 shallow marks. We reproduced those numbers on the same eight tags. The [earlier gap check](../../theories/current/return-to-rest.md) asked about going into rest. Here a whale already steeply inclined might level out after a coda, keeping the spell too short to count.

We asked whether B would lose its pose for ten consecutive seconds in the next 30 s more often after a possible other whale's first three clicks than at nearby times with similar prior posture, duration and depth. Issue at the first whole second after click three on B's clock. B had to be 2–40 m deep and inclined over 50° in one direction, head up or head down, for the preceding minute before the onset second and through the last sample before issue.

Of 1,472 rows at all depths, 541 could be B's own. All remaining 931 supplied two positive opening intervals. **Zero passed the posture and wear screen**, so none reached the follow-up or matching steps. There were no forecast pairs or estimable differences.

Could the whale have moved while A was still clicking? We [added a check](https://github.com/ormeilu/whales2human/blob/837fd7bbce86613f8b8e817c02be4b3f9e5da3cc/experiments/rest-interruption/plan.md#26-december-2026--follow-up-after-the-primary-score) after that zero. Four rows lacked buffered coverage. Of 927 with the full prior minute, the longest unbroken qualifying posture immediately **before click one** was 32 s. So the issue delay cannot explain this empty comparison under the nominal clocks.

## Hold B's past fixed and change its future

Every 30 s after one uninterrupted minute in that pose, plant a marked triplet ending 0.2 s before issue. In a separate copy of the same trace set pitch to horizontal for 180 s starting five seconds after issue. Recalculate the original rest labels, with their centred minute, three-minute minimum piece, two-minute join and five-minute minimum span. The injected turn can break a piece before it has earned its label. Count the planted starts inside a rest before the change and lost after it.

| Date (tag suffix) | Other rows with prior minute / candidates | Longest prior pose, s | Lost / counted at age 60–179 s | 180–299 s | ≥300 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| 24 Apr 2014 (114a) | 0/0 | — | 4/4 | 3/4 | 0/24 |
| 19 Mar 2015 (078a,b) | 117/117 | 3 | 36/36 | 23/35 | 0/99 |
| 26 Mar 2015 (085a) | 224/228 | 0 | 32/32 | 5/21 | 0/18 |
| 31 Mar 2015 (090a,b) | 446/446 | 28 | 80/80 | 38/80 | 0/123 |
| 10 Apr 2015 (100a,b) | 140/140 | 32 | 40/40 | 38/40 | 0/289 |
| **Total** | **927/931** | **32** | **192/192** | **107/180** | **0/553** |

Of 978 grid points (241, 184, 553 by age), none lacked follow-up, and 53 were already outside the original spans. Neither change gained any marks. The unaltered traces had 48 changes during the 30 s horizon (10, 5, 33). A **ten-second** flattening removed only 3/192 early marks, all on 085a, and none later. On 090a, the sustained change starting at second 13,565 removed the mark at 13,559. The same change starting at 13,805 left the mark at 13,799 in place.

The planned contrast passed on every deletion. Even without 10 April, the largest group, the loss was 152/152 early and 0/264 late. These are exact counts for one grid, with overlapping perturbations, paired tags on the same dates and recurring individuals. An abrupt level pitch at unchanged depth tests selection only. It gives no rate of real interruptions, and the original zero stands. The detector never had to anticipate an interruption to answer its descriptive question.

## Replay

Python 3.12 with NumPy 2.5.5, pandas 3.1.2 and SciPy 1.18.1. From the repository root, supply the pinned retagged CSV and a directory with the eight original prh10.mat files listed above. No manual labels to add.

```sh
python3 -I experiments/rest-interruption/audit.py S19A.csv S06_DIR
python3 -I experiments/rest-interruption/check.py S19A.csv S06_DIR
```

[Full output](output.txt) · [Independent count](independent.txt). The second program shares file verification and wear bounds, reads MAT arrays and CSV rows separately, counts backwards, takes explicit sliding medians and labels connected components. Both recover the same three loss counts and pre-onset maxima. The first check attempt parsed missing focal fields outside the eight tags. Restricting the reader to the planned tags before parsing fixed the error.

Credit to Jacobs et al. and the Dominica Sperm Whale Project for [S06 v2](../../SOURCES.md#s06-depth-and-posture), Assayag et al. for [S19A](../../SOURCES.md#s19a-retagged-deployment), @yesetsissenov for [S1821W](../../SOURCES.md#s1821w-wear-estimates), @boris-timofeenko for the [rest rule](../asleep/rest.py) and @Shalimov04 for the [input reader](../return_to_rest.py). The [plan](plan.md) links the manifest and spells out the time rules. All dates are reused. The original pitch is intentional for the replay, including [090b's calibration problem](../../discoveries/drifting-posture.md).

Focal labels are retrospective. No independent caller, direct arrival, hearing, full marking coverage or precise cross-sensor timing is established. Use continuous audio marked blind to movement on new dates, verify callers independently and fix eligibility before any interruption. Compare matched histories within shared activity, retaining even short spells. See the [power limit](plan.md#what-could-this-study-detect) before interpreting misses.
