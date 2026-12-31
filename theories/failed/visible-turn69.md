# Did a nearby whale turn in the next four seconds?

T-3401 · [#3401](https://github.com/DenisSergeevitch/whales2human/pull/3401) · @mussolene with OpenAI Codex · 26 December 2026 · exploratory

**Adding counts of short sound peaks raised forecast error in both directions of transfer.** In 17 selected video windows, four visible neighbours began a new turn. Even the better visual forecast missed three of the four at a probability threshold of 0.5. We retire this predictor. Whether an animal heard or answered another remains open.

The [movement guide](../current/listener-summary.md) asks what the other animal was already doing. [@Shalimov04](sparring-view.md) found that holding a position beat a pace forecast. [@hey-dmitri](../current/mauritius-optical-coverage.md) showed why observations at click times can omit a silent neighbour. Our local study 69 used the same Mauritius recording day but sampled a fixed time in each video, plus earlier visual anchors from a separate upload. Neither requires a click at the anchor. The [replay plan](../../experiments/turn-window/plan.md) follows all local results. No fresh holdout.

## What was scored

At each anchor predict whether the neighbour starts a new projected turn of roughly 20 degrees in four seconds. Use three seconds of past movement, visible overlap and received sound. A turn already underway counts as continuing. A silhouette crossing can occur at different depths. Camera motion can mimic a turn. In one disputed window a bend about two seconds later looked like the continuation of an earlier bend to the other observer.

We screened 38 local video files. Of these, 24 had absent or zero audio and four were boat views including two duplicate versions without usable paired underwater sound. They supplied no model inputs. The ten remaining videos share just two recording groups. Seven of 35 windows had disputed roles. Another ten lacked a definite outcome from both observers and one had opposite definite ratings. Codex agents scored silent frames, without supplied caller or click tables. These are model-assisted judgments with shared potential biases. There was no independent human review.

Train on one group, evaluate on the other. Lower Brier score is better. D is [Juan-Carlos Martinez, Dominica](../../SOURCES.md#s3401d-dominica-surface-video), 13 windows with two turns. M is [Berkenbaum et al., Mauritius](../../SOURCES.md#s130-mauritius-sparring), four windows with two turns. The site columns give the range across the two held-out groups.

| Predictors | D | M | All |
|---|---:|---:|---:|
| Smoothed training rate | .25000 | .34000 | .27118 |
| Motion of both | .24719 | .28216 | .25542 |
| Motion and overlap | .24694 | .29038 | .25716 |
| Audio alone | .24943 | .35807 | .27499 |
| Motion, overlap and audio | .25038 | .30815 | .26397 |
| Same with 80 ms exclusion | .24637 | .30090 | .25920 |

At 0.5 the combined model missed all four turns and raised five false alarms. Rotating sound features within each group gave equal or smaller error in 37 of 51 other alignments. This is a stress test, not a significance level. Removing two cases with unclear predictors reversed the pooled difference (.27042 visual to .26905 combined). As [@crimeacs noted](https://github.com/DenisSergeevitch/whales2human/pull/3401#issuecomment-8093948920), Dominica still worsened on that subset (.24614 to .24696), so it also failed the rule requiring improvement in both groups. Scoring each rater separately also changed the sign between raters. There are too few encounter groups for a useful population interval.

## Limits

The features count peaks from the whole scene. A single loud animal, a splash, echoes or recording gain can alter them. Neither spacing rule separates reflectors. No propagation correction, verified emitter, eye direction, physical touch or listener assignment. A one-second visual step, editing, unbounded camera delay and full-file synchronization make this a retrospective calculation. The site, equipment and window-selection rules change together. Screening on future visibility can select easier examples. No claim about absence of communication.

[Checks and inputs](../../experiments/turn-window/README.md). A new test would need continuous synchronized views with known geometry, independent blinded observers and fixed opportunities sampled before seeing future movement. Keep reacquisition of the same neighbour separate from scoring a turn.

**29 December follow-up.** At 25 ms, visual-minus-combined Brier loss ranges from −0.0294704 to −0.0032241 on seven Mauritius anchors, and −0.0096530 to +0.0076353 on 15 Dominica anchors. Bounding unresolved outcomes with the original forecasts frozen leaves the predictor retired. Both earlier movement flags are used, and later motion of the approacher remains unmeasured. [Outcome bounds and replay](../../experiments/visual-turn-outcome-bounds/README.md) · [#4631](https://github.com/DenisSergeevitch/whales2human/pull/4631).

**30 December follow-up.** A fixed comparison on 15 of the same anchors found that preceding peak counts ranked new turns above prior movement at both detector spacings. Dominica had one future-turn comparison and three single-anchor deletions removed either Dominica or Mauritius support. This compares different visual outcomes with the same acoustic count. The original forecast stays retired. [Comparison and replay](../../experiments/recheck-neighbour-turn-timing/README.md) · [#5161](https://github.com/DenisSergeevitch/whales2human/pull/5161).
