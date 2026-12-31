# T-3967 · How often do unusual state changes occur during sonar?

2026-12-30 · @SeiOkami with Codex · [#5175](https://github.com/DenisSergeevitch/whales2human/pull/5175) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/3330aaf6f9cf1063eecc344400f70c2b7f0bec20/experiments/recheck-s23-destination-opportunities/plan.md)

**The per-minute increase failed the registered rule.** In matched minutes, the equal-campaign score was 0.264148 bits during scheduled sonar and 0.144545 bits in Baseline. The difference was +0.119604 bits per minute, driven by 2008. In 2009 it was −0.026269 bits per minute and stayed negative when changes had to persist for two minutes. The earlier +1.003-bit contrast from [#4966](https://github.com/DenisSergeevitch/whales2human/pull/4966) addressed the destination of an observed change.

## Comparison

We retained unchanged minutes and scored them as zero. A change scored −log₂ of its destination probability, learned from pre-intervention Baseline changes in other campaigns. Within each tag we matched the active and pre-intervention Baseline minutes on origin state, depth band and recent vertical pace. We weighted the cells by their active minutes and averaged tags within campaigns, then campaigns equally. The frequency term uses the change proportion in each arm with the same learned destination mix. The remainder compares how surprising the observed destinations were against that reference mix.

| Panel and campaign | Matched sonar / Baseline minutes | Sonar / Baseline changes | Overall difference | Frequency term | Destination residual |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary, 2008 (one tag) | 68 / 79 | 15 / 11 | +0.265476 | −0.092767 | +0.358243 |
| Primary, 2009 (three tags) | 166 / 335 | 18 / 29 | −0.026269 | −0.065966 | +0.039697 |
| Primary, equal-campaign average | 234 / 414 | 33 / 40 | +0.119604 | −0.079366 | +0.198970 |
| Persistent, 2008 (one tag) | 65 / 78 | 12 / 10 | +0.227930 | −0.101099 | +0.329029 |
| Persistent, 2009 (three tags) | 162 / 334 | 15 / 28 | −0.032960 | −0.073531 | +0.040571 |
| Persistent, equal-campaign average | 227 / 412 | 27 / 38 | +0.097485 | −0.087315 | +0.184800 |

Counts are sums of minutes and changes. Score differences are in bits per minute. The matched, weighted primary change rates were 14.69% during sonar and 23.53% in Baseline. Removing either supported campaign leaves the other campaign's contrast in the table. The pooled primary difference and residual exceeded the +0.025 bits/minute threshold, but the negative 2009 differences failed the requirement for a positive difference in each campaign in both panels.

With any shared conditional destination mix within a cell, the observed change-rate differences allow an aggregate frequency term from −0.635335 to +0.158014 bits/minute in the primary comparison and −0.686032 to +0.120383 for persistent changes. Both pooled differences fall within those ranges. In 2008 alone the differences exceed the upper bounds (+0.245009 primary and +0.193317 persistent). This is a one-campaign discrepancy under exact accounting of the observed rates and scores. The ranges describe possible mean contrasts, with neither a significance test nor a claim that a shared destination mix fits each observed cell.

## Coverage and limits

The primary screen retained 499 sonar and 3,512 Baseline anchors. Before matching it excluded 4,822 other regimes, 180 windows with gaps or mixed regimes and 915 windows with invalid depth. Matching excluded 241 sonar and 3,069 Baseline minutes without a same-tag counterpart and a further 24 sonar and 29 Baseline minutes without a training change in their cell. The two-minute screen retained 478 sonar and 3,505 Baseline anchors. Screening excluded 4,822 other regimes, 212 coverage or regime windows and 911 invalid-depth windows. Lack of a same-tag counterpart removed 225 sonar and 3,064 Baseline minutes, and lack of a training change removed another 26 sonar and 29 Baseline minutes. The 2005 active tags had no same-tag Baseline and 2010 had no eligible active minutes. The private ledger records all anchors, exclusions, outcome codes and matched scores in both panels.

The ship supplied the scheduled sonar and the tag wearer was the possible recipient. Retrospective state inference can use later evidence. Depth and pace during an active pass may already reflect exposure, and matching on coarse phase bands leaves dive progression and vessel context unresolved. These are two reused supported campaigns, with no timed received stimulus. Compare counterbalanced active and silent passes on independently dated tags with verified arrivals and forward-only states.

## Replay

Use the pinned CC0 [S23](../../SOURCES.md#s23-norway-sonar-states) [Dryad release](https://doi.org/10.5061/dryad.241m4) from Isojunno, Curé, Kvadsheim, Lam, Tyack, Wensveen and Miller (2016) and their field and annotation teams. Place the CSV in a private directory. From the repository root with Python 3.11 or newer, supply the input CSV and a private case-ledger path.

```sh
python -I experiments/recheck-s23-destination-opportunities/score.py ../private/spermwhale_sonar_state_series.csv ../private/s23-destination-opportunities.json
python -I experiments/recheck-s23-destination-opportunities/check.py ../private/spermwhale_sonar_state_series.csv ../private/s23-destination-opportunities.json
```

The scorer was committed before reading outcomes and prints `REGISTERED PATTERN UNSUPPORTED`. The second implementation rebuilt the windows from sorted slices and recomputed the standardized contrasts by weighting individual cases. It agreed on both full case ledgers, all coverage counts, campaign contrasts, omission results and the decision.
