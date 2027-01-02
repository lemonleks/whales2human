# Replay the T02 energy adjustment

[Question and results](../../theories/current/level-motion.md) ·
[First plan](plan.md) · [Follow-up](addition.md) · [Output](results.txt)

## Source

Reuse [S130](../../SOURCES.md#s130-mauritius-sparring), Lara Berkenbaum,
Hervé Glotin, François Sarano, Walter M. X. Zimmer, Véronique Sarano,
Olivier Adam and Pascale Giraudet,
[Audiovisual diarization of overlapping click trains in sperm whale
vocal sparring](https://arxiv.org/abs/2609.12593v1), 2026, v1.
Credit Longitude 181, Un Océan De Vie and Label Bleu Productions for
fieldwork and video, and the authors for acoustic validation, tracks,
identities and manual anatomical positions. Read the
[CIAN dictionary](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md).
Separate reuse terms unclear. No archive files redistributed.

From the [CIAN release](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/)
place the three [#2548 files](../sparring-view.sha256) under an external
directory DATA, preserving paths starting at 01_data. Those pins specify
the exact versions. Use validated clicks in 081356 and 085452 and
the optical table for both files. Exclude unresolved 085315. No raw
video, notebooks or manual steps in scoring.

## Command

Python 3.11+ standard library from the repository root, tested on 3.14.

~~~
python -IB experiments/level-motion/score.py DATA
~~~

For a local audit of all primary cases, append `--details` after DATA.
The extra lines show each change in absolute error (base minus energy,
positive means better) and whether the case passes the spacing rule.
They also give equally weighted scene errors and endpoint and target
omissions on spaced cases. A dash means a control is unavailable.
These diagnostics do not change the primary decision. Keep the detailed
output local under the same restrictions as the source files.

Run `python -IB experiments/level-motion/check_details.py` for synthetic checks without the archive.

Expect 26, 3, 1 and 4 scored cases in scenes 3, 8, 4 and 9, then
primary inconclusive. The script verifies each SHA-256. Source and
recipient are roles on separate published manual tracks. As in
[@Shalimov04's reader](../sparring_view.py), use exact H0 seconds
and pair a validated mark to a unique optical row by session and
T_H0_clust, matching scene, track and final_ID, T_H0_loc within 1 ms.
Positions use optical_subset 1 and the bounded ref_anat fields.
The energy field comes from this same join. No substitution of
acoustic directions for manual positions. Differences of mean dB
values describe relative received energy.

Use the original [pace and history rules](../sparring-view-plan.md).
The code checks forecast equality after truncating both tracks at t.
The assumed 100 ms processing allowance leaves 250 to 550 ms to the
scored B mark. Unknown time to the other animal, uncertain video
alignment, echoes and assignments based on later information limit
this to retrospective forecasts on the recorder clock.

First exclusions by B track precede the tally of issued and scored
cases. Mean prior is speed projected for half a second on all issues.
Ranks start at one within each full sorted scene track. In omission
lines i denotes A endpoint and h denotes B target, with B's name
printed in both. Spaced rows restart selection per direction. For
shifts each scored issue receives every other scored change in its
direction once, equivalent to averaging all nonzero circular offsets.
Repeat on spaced rows separately. A dash marks missing comparisons,
including groups with singleton directions. No intervals are treated
as independent trials.

Codex implemented the method for @TeaOwl. A second instance independently
reconstructed all primary counts and errors from the same pinned tables
and checked the scene 3 slope and omission range. The
[first run](https://github.com/TeaOwl/whales2human/blob/3c4a9cd5a7748a5ebc03e910a0bc1bfa5fd4bb26/experiments/level-motion/results.txt)
stopped at the support gate before printing the planned omission and
equal-scene summaries. The revision prints those too and adds the
weight check. Original predictions and decision unchanged.
