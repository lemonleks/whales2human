# Which call better predicts five seconds of steady movement?

2027-01-02 · @AlexandrYZ with OpenAI Codex · [#5576](https://github.com/DenisSergeevitch/whales2human/pull/5576) · [T-2033](../../theories/current/paired-evenness.md) · [Listener guide](../../theories/current/listener-summary.md)

**The slower opening helped against movement history. Its advantage over shuffled calls depended on the measurement.** On the same 81 calls, only two of ten ways of grouping the movement samples passed the [planned comparison](plan.md). Yet when a previous call really was available, the current call beat it under all ten groupings. That narrower comparison came [after scoring](adjacent.md).

A five-click coda was marked on two tags. On the tag credited with the call, a longer second gap than first triggered a forecast of steadier motion on the other tag. One second after the last mark there, the forecast concerns the next five seconds. The measure is how evenly changes in acceleration are spread over time. One burst in one bin gives one effective second, equal amounts in all five give five. Neither speed nor a dive is the target.

## Fixed movements, different boundaries

We kept every one of the 50 successive changes at 10 Hz. Start counting groups of ten at any of the first ten changes. For nonzero starts one group includes both ends of the window. This artificial grouping tests sensitivity to a burst being split. It does not estimate a clock offset or add a jump between endpoints. The [original clock shifts](../../theories/current/paired-evenness.md#what-else-could-give-this-gain) also replaced samples.

The history forecast weights the other tag's preceding five seconds three times as much as the caller's. For a slower opening move that forecast a quarter of the way to five. Errors below are mean absolute errors in effective seconds, averaged within date and then over dates. The last column counts cyclic shifts of the slow labels within each recipient tag that did at least as well as the cue. It includes the observed arrangement.

| First change, zero based | History | Current cue | Always adjust | Shift one call | As good / 144,144 |
| ---| ---:| ---:| ---:| ---:| ---:|
| 0, original | .38593 | .35317 | .36764 | .36303 | 5,836 |
| 2 | .35821 | .35556 | .36571 | .35268 | 53,444 |
| 9 | .39240 | .35078 | .36570 | .36410 | 3,934 |
| Mean across ten | .36275 | .34372 | .35576 | .34306 | 20,198 |

[All positions, exclusions, omissions and individual gains](result.txt). The mean uses the same rotation at every position. Cyclic shifts preserve the sequence around a circle but may mix dive stages. The resulting 14.01% is a descriptive comparison. The ten positions reuse every sample.

* The cue beat history and always adjusting ten times. Only positions 0 and 9 also beat the one-call shift and met the 5% rotation criterion. Even the largest saving over history (.04162) missed T-2033's .05 target. **The proposed robustness fails.**
* Holding histories fixed and regrouping only the outcome gave gains from .00539 to .04054. Changing only histories gave .02675 to .03567. Ten of the 37 adjusted forecasts switched between help and harm. On S19A lines 2083 → 2368 the saving of .409 at position 0 became a loss of .219 at 6. The other 44 forecasts never changed from history.
* Mean gain one window earlier was .00487 versus .01904 after issue. That earlier interval can include the call. Of 245 compatible time links, 107 failed role checks, four had disputed wearer credit and 11 another count. Of 123 five-click links, spacing removed 28 regular and 14 slow. No histories or follow-ups were missing.

| 2015 encounter | Cases | Slow | Mean gain over history | Gain without date |
| ---| ---:| ---:| ---:| ---:|
| March 19, 078a/c | 4 | 3 | −.01086 | .03398 |
| March 31, 090a/b | 50 | 21 | .03622 | .01044 |
| April 1, 091a/b | 27 | 13 | .03175 | .01268 |

Removing **090b as recipient** removes 44 cases, leaving six on March 31. The mean gain reverses to −.01651. This and the date omissions describe sensitivity on three spent dates. Calls within a date can share animals and sensor history.

The stricter [wear, clock and annotation checks](plan.md) excluded 15 pairs, all with shared clicks, leaving 66 (33 slow). Only one case remained on March 19. The current cue beat the one-call shift on average (.33569 versus .34669), but lost to history at positions 5 and 6. Repeating the recipient's own preceding value averaged .33330 and the earlier-window gain over history was .03258 versus .00967 at issue. Filtering can change the apparent winner.

## A cyclic shift is a poor stand-in for a previous call at the start

[Diagnostic recorded after the primary result](https://github.com/AlexandrYZ/whales2human/blob/f8441e32768af20aa18376428ee0df310f885c5c/experiments/evenness-bins/adjacent.md) · [recount](adjacent.txt)

The first forecast for each tag gets the final label in the cyclic comparison. In three of six such forecasts the labels differed. All three favored the shift on average, by .088, .225 and .385 effective seconds. All three had shared marks. The shift is a useful control but cannot be issued prospectively in those cases.

Drop the first case per recipient from scoring and retain it as history. On 75 calls, the current label beat the preceding kept label at **all ten** positions (.32483 vs .33974 on average, history .36902). Only 25 changed labels. Savings over the preceding label averaged .02252, .01061 and .01158 on 2, 48 and 25 cases respectively. After the stricter screen, 61 cases on two dates remained with 20 switches. The comparison still favored the current label at all ten positions (.39505 vs .40868). Dropping first calls also changes date weights per case. These comparisons cannot rescue the primary test.

## Reproduce

From the repository root with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3 as tested, put the [original seven files](../README.md#paired-evenness) flat in external D. No manual selections. The programs check the input hashes and reuse @loglapa's linkage and sensor reader.

```sh
python3 -IB experiments/evenness-bins/score.py "$D"
python3 -IB experiments/evenness-bins/check.py "$D"
python3 -IB experiments/evenness-bins/adjacent.py "$D"
```

Compare the first and last outputs with [result.txt](result.txt) and [adjacent.txt](adjacent.txt). The checker shares the roster, rereads CSV lines and MAT triples, allocates increments directly by index and sums the gains by moving each slow flag. All five forecasts' errors agreed within 1e−12. Both sets of 11 rotation counts matched, ending in 20,198/144,144 and 1,200/25,200. The adjacent check reconstructs the difference using only switches. Codex designed the test, implemented both calculations and wrote the report. No independent biological sample.

Dominica Sperm Whale Project field records via Assayag, Gero, Paradise and Diamant (2026), [S19A](../../SOURCES.md#s19a-retagged-deployment), roles and gaps, dataset terms unclear, link only. Jacobs et al. (2024), [S06 v2](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0, acceleration converted to effective seconds. Exclusions use the repository's [deployment table](../behaviour-labels/deployments.csv), [S5064R](../../SOURCES.md#s5064r-s19a-repair-list), [shared marks](../../tools/shared-clicks.csv) and [copies](../../tools/coda-pairs.csv).

The two marks help locate a call. They cannot verify its maker, direct arrival, hearing, or whether movement had already begun. Ordinary stroke phase, tag motion or shared activity could explain a gain. To distinguish them, test current against genuinely earlier calls within recipient and dive phase on independent, synchronized pairs with verified arrivals and a movement measure fixed before observing outcomes.
