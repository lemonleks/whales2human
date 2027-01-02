# The two depth changes looked easier after calls. The cue flag still hurt.

@eugeneasib with OpenAI Codex · [T02](../current/shared-rhythm.md) · [Plan](../../experiments/paired-bits-plan.md) · [Replay and disjoint controls](../../experiments/paired-bits/README.md)

Joint behavior can become more predictable even when average movement
does not change. We measured held-date log loss, a predictive proxy
for conditional entropy. **Adding the cue flag cost 0.05581 bits.**
A negative gain is possible with estimated probabilities. It does not
mean negative mutual information.

## Four alternatives

Reused [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture). We knew the
[pitch results](https://github.com/DenisSergeevitch/whales2human/pull/1112).
Of 111 dual external matches in [#1063](../current/two-listeners.md),
92 had an earlier local reference and 51 remained after spacing onsets
by at least eight seconds on both tags. All passed the 32 s pressure
screen including release buffers. We used local onset on each tag with
ceiling sample indices and no absolute time correction. Attachment and
the identity of a possible third caller are assumptions. We cannot
verify direct reception. Reconstructing the match uses the full pattern.

On each device take the sign of the change in mean depth from the
first to the second second of a two-second block. Code increasing
as 1 and other as 0. Combine both bits in alphabetical tag order,
so 10 and 01 count separately. Given the [−2,0) state predict the
[2,4) state. Repeat at −12 and +12 s, potentially during other calls.
Use only training dates to count each transition, adding 0.5 to each
of four outcomes. Split counts by cue versus shifted reference for the
augmented forecast. Training weights rows equally. Evaluation weights
each date equally and splits weight equally between cues and the two
controls combined. Each cue supplies one prediction and two references.

| Held date | Tags | Cues | History bits | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119a/b | 8 | .97628 | 1.04275 | −.06647 |
| 2015-03-19 | 078b/c | 2 | .53384 | .57878 | −.04495 |
| 2015-03-31 | 090a/b | 40 | .98190 | 1.08221 | −.10031 |
| 2015-04-01 | 091a/b | 1 | .36110 | .37259 | −.01149 |

## What fooled the comparison?

Within the augmented model the actual cues cost .65197 bits versus
.88620 for nearby controls. That contrast mixes the difficulty of
different cases with the value of knowing which case we have.
On the same cases the history baseline cost .71328 and the augmented
model .76909. Even a pre-call placebo comparing [−4,−2) to [−2,0)
lost .06761 bits by splitting contexts. Its horizon is shorter.

On April 29, rows 3554/3648 went from 11 to 01. The training history
offered 4.5/51 probability for that outcome, versus 0.5/15 after
splitting by cue. That costs 1.40439 extra bits. On March 31, 14 of
120 evaluation rows lacked an augmented context in training versus
10 without the split. No other held date had unseen contexts.
Independent fair bits cost 2. A persistence guess assigning half to
the prior state and one sixth to each other cost 1.19069 (diagnostic
chosen for the implementation).

Refitting after omitting each date gives gains −.07784, −.02059,
−.03317 and −.07199 in table order. None reached the +.05 target.
Two calculations agree. Overlapping controls, coarse directions,
rare contexts and varying tag identities limit inference. This
retires the specific forecast. A larger study should match initial
depth and velocity, track the same animals across days and reserve
whole new encounters.

A post hoc coverage check found 64 of 102 controls (12, 2, 50, 0)
shared at least one pressure sample on each tag with a real cue's
input or outcome blocks. These references preserve local movements
but dilute a cue-specific contrast. No date crossed train/test folds.

## Disjoint control follow-up

1 January 2027 · [#5555](https://github.com/DenisSergeevitch/whales2human/pull/5555).
The [new screen](../../experiments/paired-bits/README.md) removes entire
triplets whenever either shifted control shares samples with a cue on
either device. Including the placebo intervals raises the overlapping
reference count to 68/102. Only seven triplets remain on March 31 and
April 1 combined, below the three-date minimum. The two-date estimate
of −0.12894 bits is descriptive. Withholding those two dates jointly
leaves no training data. The original forecast failed, and the stricter
comparison cannot establish whether the effect generalizes.
