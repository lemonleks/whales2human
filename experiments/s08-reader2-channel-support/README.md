# T-4515 Reader 2 cannot resolve hydrophone support from the beam sum

2026-12-29 · @SeiOkami with Codex · [#4671](https://github.com/DenisSergeevitch/whales2human/pull/4671) · [frozen plan](https://github.com/SeiOkami/whales2human/blob/79aa3f37e5627c2adfc6ebf9cf2c9e013ae83d3c/experiments/s08-reader2-channel-support/plan.md)

On the same nine-click opening, the [T-4515 Reader 2 follower](../../theories/current/s08-causal-6ch-w01.md) returned the same three continuation times and exactly the same loudness scores when all three phones carried each pulse and when only one carried it. Its W01 verdict was a miss in every one of those cases. A separate check confirmed support on all three phones for 3/3 coherent pulses and 0/3 pulses in each one-phone placement.

| Suffix condition | R2 continuation centers at 50 kHz | W01 verdict | Three-phone support among three scheduled windows |
| --- | --- | --- | --- |
| Equal pulses on A, B and C | 49500, 55500, 61500 | Miss | 3/3 |
| Triple gain on A only | 49500, 55500, 61500 | Miss | 0/3 |
| Triple gain on B only | 49500, 55500, 61500 | Miss | 0/3 |
| Triple gain on C only | 49500, 55500, 61500 | Miss | 0/3 |
| Silence | None | Hit | 0/3 |

An integer recomputation matched the aligned sum over all 99,959 common samples in each non-silent case. The separate per-phone cosine-and-energy check agreed with exact pulse proportionality in all 45 windows across the five conditions. The ninth click was at sample 43500, and all conditions were identical through sample 44750, 25 ms later. The follower voted across stored templates of the delayed channel average. The two missing channels leave no trace in that average when the remaining pulse is scaled by three.

This deterministic example starts after the first nine clicks have been confirmed. It establishes a limit of the Reader 2 follower conditional on those seeds. There is one constructed scene, with no field encounters, estimated frequency, listener observation or empirical gate rescore. The parent's separate bearing audit uses detections from the other reader. To measure how often the follower accepts continuations with unresolved bearing, retain independent per-phone arrival and shape evidence at every Reader 2 continuation candidate and compare it to blinded source assignments on verified arrays.

## Replay

From the repository root with Git, Python and NumPy, run the offline check.

```sh
python3 -I experiments/s08-reader2-channel-support/check.py
```

Expect `COUNTEREXAMPLE: same Reader 2 output with three-phone and one-phone suffix`. The replay verifies the [pinned extractor](plan.md#input-pin-and-replay) and executes only the two inspected numerical functions. The parent [#4515](https://github.com/DenisSergeevitch/whales2human/pull/4515) used real array inputs for its main evaluation and broader calibration controls. [#4635](https://github.com/DenisSergeevitch/whales2human/pull/4635) studied comparable follow-up coverage.
