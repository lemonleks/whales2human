# When two whales are in view, can recent head positions assign a click?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR study

Reuse [S130](../../SOURCES.md#s130-mauritius-sparring) from
Berkenbaum et al. and [T-2545](../../theories/failed/sparring-raw.md).
Mauritius, 4 May 2023. Published annotations and counts known.
Use [validated/optical table hashes](../sparring-raw.sha256).
Session 081356 scenes 3 and 4, Ali/Daren tracks 3/4 and 6/5.
085452 scenes 8 and 9, tracks 8/9 and 11/10. Exclude 085315,
its identities are unresolved. No time shift. Use T_H0 seconds.
Within session match validated rows with is_focal=1 to a unique
optical record by exact decimal T_H0_clust=T_H0, same track and
scene, mapped final_ID, optical_subset=1, |T_H0_loc−T_H0|≤.001 s.
Drop any mark within .003 s inclusive of another validated-table
row in that session, regardless of its role. No inference of silence
from this screen. Names come from audiovisual track attribution,
potentially propagated from a few frames to a whole sequence.
The optical table is sampled at clicks, not at regular video frames.

Unlike [#2717](https://github.com/DenisSergeevitch/whales2human/pull/2717)
test competition between both named tracks. At each eligible click hide
its name and optical position. Require finite acoustic_x/y_fov and
ref_anat_x/y_fov. Within scene find the last eligible optical record
of each whale aged .05 to 1.00 s inclusive before the query.
Abstain if either is missing. Compare the query acoustic projection
with each previous anatomical position by Euclidean distance in
image-plane degrees. Predict nearer, compare to picking the more recent
reference. Give half credit on ties. Also compare distance to each
whale's median x,y over **all other** eligible marks in this scene,
including future ones, as a diagnostic for fixed side bias. Skip
that diagnostic if any reference is missing. At a stricter gate issue
a name only if just one prior position is within 10 degrees inclusive.
Report its coverage, correct and wrong. Also mask the correct
candidate: how often would the rival alone be within ten degrees?

Use only two-name scenes. Report by scene and name, pooled counts
and macro accuracy (equal names within scene then equal scenes).
Sensitivity varying max age to .5 and 2 s and leave one scene out.
Evidence of useful tracking requires ≥5 scored clicks per name in
each of ≥3 scenes (retain all scenes with both names in score),
primary accuracy ≥.80, ≥.10 above recency and positive gain after
each omission. Otherwise failed or insufficient. The reference
schedule can leak identity and original labels used direction.
This can test internal assignment consistency only. Video without
click-conditioned sampling would be needed for external accuracy.

No listener, action, causal ordering or forecast horizon assigned. Previously studied encounters only. No reserved test set, independent replication or progress change. Base revision `da5ea16887bf82a157260ee8d5582ea6ca8b3151`.
