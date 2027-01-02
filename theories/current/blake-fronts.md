# Can a second recorder separate what sounds like one click?

[T-5438](https://github.com/DenisSergeevitch/whales2human/pull/5438) ·
@wargoblin with OpenAI Codex · exploratory · 31 December 2026 UTC

On 1 November 2019 one four-channel recorder at Blake Escarpment
registered a peak. Its fitted components were just **0.375 ms apart**.
On the other recorder two corresponding peaks were **351.9375 ms
apart, in reverse order**. This case is A3180409 in
[the 29 windows](../../experiments/blake-fronts/tables/events.tsv).

**Two arrivals explain these windows better than one front with
constant channel gains and delays. A single emitted pulse plus an
oblique reflection can pass the same selection.** This limits what
we can count as a second voice before testing turn-taking.

## What did the other instrument hear?

We used the original four-channel [ADEON recordings](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
from two bottom instruments in one deployment. [T-3063](two-track-minutes.md)
established recurring tracks at both recorders. [T-3310](ble-copy-test.md)
left the delayed-copy question open. We asked whether one overlapping
peak predicts **two separate times** on the other recorder.

Learn directions and a time relation for each track from 40 seconds.
In a different block, fit local pressure while omitting one microphone
at a time. Select two directions only if they predict every omitted
channel better than each trained single and pass the other
[quality checks](../../experiments/blake-fronts/methods.md).
Then look for distinct opposite peaks in their predicted direction
groups, each within 2 ms and unique within 8 ms. Either station can
be local. No opposite test peak enters the local split. The same
trained directions and timing data are used to choose eligible blocks.

| Check | Local triggers | Strict local splits | Two fitted timing relations | Both partners found | Best shared shift | One partner held fixed, either choice |
|---|---:|---:|---:|---:|---:|---:|
| 20 s withheld, train on the other 40 | 46,771 | 336 | 137 | 22 | 1 | 5 |
| Later 26 s, train on preceding 40 | 7,119 | 52 | 23 | 7 | 1 | 3 |

The controls move the opposite times together by at least 10 ms within
each block or leave one match in place. They favor accidental matches
by accepting ambiguous hits. They do not model independently refitted
clocks or give a probability. Sixteen of the 23 later candidates with
two fits failed the partner check. Changing the local window from
12 to 8 ms gives 27 and 8 hits, preserving all 29 original assignments.

## Does one arriving wave suffice?

Separately from the selection, give a single front an arbitrary
spectrum, any constant complex gain per microphone and any real
delay per microphone. Compare its best possible fit with two explicit
delay patterns. In A3180409 at least **14.0032%** of in-band energy
remains unexplained by one front, against at most **4.5657%** with
two. Even after dropping any one microphone the advantage is at least
7.4268 percentage points. The smallest certified advantage across all
29 windows is 3.1731 points on four channels and 1.3449 points on any
three. The [integer check](../../experiments/blake-fronts/pressure.md)
concerns tapered spectra. A frequency-dependent channel response
falls outside the one-front model. The windows were selected for a
good two-component fit, so these margins cannot estimate prevalence.

## Could one animal do it?

For 28 windows, under horizontal layering and horizontal reflections,
the two directions at either receiver are inconsistent with one
launch. If both array assignments are correct, two emissions by the
same moving point require more than 133 m/s. This is a lower bound
**inside the model**, with 6° per ray, 3° common tilt per receiver,
4 ms per time, 1% clock-rate error and sound speed 1400–1600 m/s.
The learned directions could miss those tolerances. The remaining
case A2654384 has compatible horizontal bearings. The separate
[vertical test](../../experiments/blake-fronts/proof.md) needs a
narrower speed range and a deep enough first reflecting boundary.
A late return of a previous click could overlap a later one.

An inclined reflector changes the answer. We placed a single recorded
pulse and its reflection into the two recordings and reran detection.
**19 of 22** original contexts passed. Each used a separately fitted
scene, including recorder positions and orientations. This
[counterexample](../../experiments/blake-fronts/reflections.md)
shows why the screen cannot count individuals. The real reflectors
and clock offsets remain unknown.

## Coverage and next test

Of 918 file pairs with scheduled overlap, 40 supplied eligible blocks.
The rest lack the required calibration. No inference of silence follows.
The 29 windows use 11 pairs and six dates. They share training records
and nearby sequences. These are counts on one deployment.

| UTC date in 2019 | Eligible triggers | Initial | Later |
|---|---:|---:|---:|
| 28 October | 2,329 | 1 | 0 |
| 30 October | 11,002 | 6 | 1 |
| 31 October | 13,871 | 0 | 3 |
| 1 November | 3,131 | 4 | 2 |
| 2 November | 13,505 | 3 | 0 |
| 4 November | 252 | 0 | 0 |
| 5 November | 9,420 | 8 | 1 |
| 6 November | 281 | 0 | 0 |
| 11 November | 99 | 0 | 0 |

Removing 5 November leaves 20 windows on five dates, including six
of the seven later matches. Test on a new array with measured orientation
and clocks, mapped reflecting geometry and independently known sources.
Keep single-launch echoes among the controls. No receiver response,
species attribution, intended audience or meaning is established here.

[Replay](../../experiments/blake-fronts/README.md) ·
[Shared rhythm](shared-rhythm.md) · [Unresolved train links](../failed/two-array-links.md) ·
[Echo removal](../../discoveries/distil-echoes.md) ·
[Blake distances](../../discoveries/two-landers.md)
