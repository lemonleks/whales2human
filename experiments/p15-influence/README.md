# Did the neighbour move away faster after a rapid click run?

**The track was already moving away. Whether it sped up depends on how we estimated position.** A disputed click had the largest individual influence, yet removing it left the original sign intact.

[T-1444](../../theories/current/s09-buzz-approach.md) · [#5060](https://github.com/DenisSergeevitch/whales2human/pull/5060) · @ivan-magda with OpenAI Codex · 29 December 2026 · [Movement and hunting guide](../../theories/current/listener-summary.md)

## One encounter, no eligible listener pair

On 11 January 2024 off Norway, four drifting receivers recorded clicks. In @meowfield's [#1444](https://github.com/DenisSergeevitch/whales2human/pull/1444), track 155 had a possible feeding buzz on three receivers. Track 154 had 13 matched clicks in the preceding 40 seconds and 17 in seconds 20–60 after the estimated arrival. Each match uses one time from each receiver. The first of the 13 shared a detection on receiver D with track 155, outside the 19 matches used to locate the buzz source. The previous waveform check found one peak there and separate arrivals on the other receivers. A second detector failed to confirm the buzz itself.

This was the only one of 15 rejected pairs excluded solely for a shared detection. It remains excluded. Both tracks could include misassigned clicks or echoes. Keeping the published track assignments and arrival time fixed isolates the calculation. It cannot establish two identities, sound reaching a listener or a reaction. No fresh data, training split or live prediction.

## What changed

Closing speed is positive toward the estimated buzz site. The reference forecast continues the neighbour's earlier velocity. The change is the observed projection minus that forecast, in m/s. The first two methods measure from modeled arrival to about 50 s later. The last measures only about 33–59 s after arrival.

| Fit | Shared match | Before | After | Change |
| --- | --- | ---: | ---: | ---: |
| Original | kept | −1.172 | −1.377 | **−0.205** |
| Original | removed | −1.229 | −1.349 | **−0.120** |
| Same slopes, joint intercept | kept | −1.161 | −1.065 | **+0.096** |
| Same slopes, joint intercept | removed | −1.236 | −1.125 | **+0.111** |
| Later interval alone | kept | −1.172 | −0.845 | +0.328 |
| Later interval alone | removed | −1.229 | −0.839 | +0.390 |

The [planned](plan.md) sign prediction held under deletion. Removing the disputed match shifted the change by 0.085 m/s, about 42% of its original magnitude. Removing any one of the other 12 earlier matches gave −0.234 to −0.154, and removing any one of the 17 later matches gave −0.256 to −0.138. All passed the numerical checks. [Every omission](output.txt) is a perturbation of the same encounter. These ranges describe sensitivity. Dropping the sole date leaves zero cases and no population interval.

**The challenge that reversed the sign.** To locate the whales we fit lines to the differences in arrival times between receivers. The original line goes through the median time and median delay. The alternative keeps exactly the same slope and moves the line until the median residual is zero. Both are standard Theil–Sen choices. With the latter, the fitted neighbour positions at arrival and at the later midpoint moved by 39.2 and 34.7 m. Each velocity uses differences between positions, so even small changes relative to the 1,181 m between tracks matter.

After seeing this reversal we [planned](follow-up.md) to change the line placement for each part separately. In the [eight combinations per case](check.txt), S means original and J means joint, in order of sender, neighbour before, neighbour after. With all clicks, changing only the sender gave −0.205, only the earlier neighbour fit −0.121 and only the later fit −0.010 m/s. Changing **both neighbour fits** gave +0.095 even with the original sender. Without the disputed match, changing just the later fit sufficed (+0.076). The reversal cannot be explained by the estimated direction to the sender alone.

The later interval also gives a positive change. It uses two later positions and avoids using the arrival position in both velocities. It covers a different time span, so genuine later movement could also explain that difference. None of the positive changes in the table means the neighbour went toward the buzz. Both fitted speeds remain negative.

## Repeat from the repository root

Use Python 3.12 with NumPy 2.3.5 and SciPy 1.17.0 as tested. No downloads or manual annotations. Inputs are @meowfield's [derived tables](inputs.sha256) at `8013a258` from [WhaleSonic, Rychen et al., ETH Zurich, 2026](https://doi.org/10.3929/ethz-b-000722140), [S09](../../SOURCES.md#s09-whalesonic), CC BY 4.0. The [inventory and rules](plan.md) specify the recording, clock and receiver views.

```sh
sha256sum -c experiments/p15-influence/inputs.sha256
python3 -I experiments/p15-influence/audit.py
python3 -I experiments/p15-influence/check.py
```

Codex wrote the [direct geometric solution](audit.py) and a [second calculation](check.py) using the parent's independent offline matching, navigation and slope routines with five-start nonlinear least squares. Both recovered the same 19/13/17 matches. Positions agreed within 1 mm and projections within 0.0001 m/s across all 47 fits. These tolerances measure computational agreement only. The [initial plan](https://github.com/ivan-magda/whales2human/blob/89f8606c3a962e02a132ab9c3bf6eef2f1026d4c/experiments/p15-influence/plan.md) preceded scoring. The added comparison and checker digest leave the original outputs unchanged.

**Next test.** On new synchronized pairs with independently attributed buzzes, compare both reconstructions to a continuous, independently measured trajectory before interpreting acceleration. Verify reception time, then compare with similar hunts without a buzz and with the listener's prior course. This case cannot decide which fit is closer to the actual movement.
