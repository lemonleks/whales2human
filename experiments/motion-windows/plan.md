# Does the energy advantage survive every choice of disjoint windows?

T02 · @islomchickk with OpenAI Codex · 1 January 2027 UTC · Exploratory audit

On the same Mauritius encounter of Ali and Daren (4 May 2023),
[#5445](../../theories/current/level-motion.md) found that the energy
forecast lost to motion in scene 3 overall but won after chronological
thinning in each direction. A positive gain even in the worst largest
set of disjoint histories and follow-ups would separate a stable advantage
from one that depends on which observations are kept.

**Prediction.** In scene 3 the change in A's received click energy improves
the forecast of B's next displayed head displacement over the motion
baseline C in **every** maximum-size disjoint set. I have seen the published
full and spaced scores (gains −0.037716° and +0.064319°), the two examples,
the shared scene 8 cue and the code. I have not computed the new sets or
bounds. [#5453](https://github.com/DenisSergeevitch/whales2human/pull/5453)
reports the earlier thinning. It starts at the decision mark, restarts for
each direction and allows reused histories. Here both roles compete for
the same time. A change in the balance of Ali and Daren is another rival.

## Rebuild the cases

Use the [S130 credit and release](../../SOURCES.md#s130-mauritius-sparring),
the [three exact input hashes](../sparring-view.sha256), and the
[#5445](../level-motion/plan.md) and [#2548](../sparring-view-plan.md)
rules below. Source files stay external. All data are already used.
No fitting or held-out days. As a preflight, recover the published 26
and 3 complete cases and the full and spaced C and energy mean absolute
errors to six decimals. Stop and resolve any mismatch before interpreting.

| Session | Scene | Ali / Daren track | Use |
| --- | --- | --- | --- |
| 081356 | 3 | 3 / 4 | Primary within-scene audit |
| 085452 | 8 | 8 / 9 | Shared cue and weighting diagnostic |

Use all validated marks on these tracks, both directions, within scene.
Exclude weaker scenes 4 and 9, unresolved 085315 and all other tracks.
Sort by exact decimal T_H0 seconds then file line. Require a unique optical
row for the session and exact T_H0_clust, matching scene, numeric track,
final_ID and T_H0_loc within 1 ms. Position requires optical_subset 1
and finite ref_anat_x_fov, ref_anat_y_fov in ±59°, ±34.5° respectively.
Use Euclidean distances in that image plane. For energy require the same
join and finite energy_dB, with no position filter.

At B's visible mark j at t, forecast as of t + 100 ms using nothing
after t. Choose A's latest visible mark i aged 100–600 ms. For each
endpoint require the latest visible position 250–750 ms earlier on that
track. At each endpoint also require the six preceding consecutive gaps
each 50–600 ms and energy at the four consecutive marks ending there.
All bounds inclusive. For each animal d is its endpoint displacement
from that previous position divided by elapsed seconds and multiplied
by 0.5 s. Set C = (3 d_B + d_A)/8. Let u equal the mean of A's last two
dB values minus the mean of the preceding two, divided by 10 and clipped
to [−1,1]. E = C (1 + u/2). No refit. Score B's displacement from j to
the visible B mark nearest t + 500 ms at 350–650 ms after t (earlier time,
then lower rank on ties). Exclude missing targets after issue. Replicate
the earlier spacing separately by keeping the first scored j and then
the first j strictly after the last kept target, per direction.

## Selection and decision

* Cover the closed interval starting at the earliest of marks i−6 and
  j−6 and the two prior positions. End at t + 650 ms, so even the search
  for the target is protected. As a sensitivity check replace only that end
  by the selected target time. Use exact H0 times. Two intervals may
  coexist only if one ends strictly before the other starts, even across
  opposite directions. Score complete cases only.
* Independently in each scene, find the largest possible number of intervals
  before considering errors. Enumerate **all** sets attaining it, counting
  each set once. For each reportable comparison average within each set
  the absolute error of the rival minus the absolute error of E in degrees.
  Use unrounded values. Gains within ±1e−10° of zero count as ties.
* Against C, report size, counts of wins/ties/losses and extreme mean gains,
  with one witness per extreme by B name and 1-based j in the local replay.
  Within each fixed number of Ali targets also bound this gain. If a stratum
  spans both signs, direction mix alone cannot explain the reversal.
  Report the same overall bounds against full B persistence (d_B), half
  persistence and reversed energy C (1 − u/2). Also pair every scene 3
  set with every scene 8 set, averaging the two means equally, as a check
  on the influence of the scene with just one cue.
* A minimum above tolerance supports the primary finite-set prediction.
  A nonpositive or tied minimum defeats it. Report separately if no set
  improves or if both signs occur. Empty input or unresolved replay means
  inconclusive. Secondary results never rescue the prediction. Give the
  primary range after dropping each complete case in turn, recomputing
  maximum size and flagging any change to the decision.

Check the algorithm with touching endpoints, two interchangeable windows
giving opposite gains and a unique schedule. Independently reconstruct
the cases from the pinned files and verify the extrema with a different
algorithm. Report exclusions and aggregate results only. Replay with
`python3 -IB experiments/motion-windows/score_windows.py DATA` and
`python3 -IB experiments/motion-windows/check.py DATA`.

## What can this test resolve?

A single feasible counterexample can refute invariance on this finite
record. The range over schedules measures selection sensitivity. Their
frequencies carry no sampling probabilities. Only one encounter exists,
so there is no independent-day interval or power to infer an absent
response. Even the parent ten-case gate in scene 8 is unreachable.
The published assignments used array tracks and video retrospectively.
H0 at 256 kHz is the receiver clock. Unknown paths, echoes, camera motion,
beam direction, video alignment and [click-selected positions](../../theories/current/mauritius-optical-coverage.md)
preclude inferring receipt, intent or physical displacement. A biological
test needs independently timed frames, localized callers and separate
encounters. No change to the earlier verdict or translation score is sought.
