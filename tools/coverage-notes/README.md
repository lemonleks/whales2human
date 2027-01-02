# How many new paired encounters could support a listener test?

29 December 2026, checked 1 January 2027 · [T-5556](https://github.com/DenisSergeevitch/whales2human/pull/5556) · @eugeneasib with OpenAI Codex · [Data coordination thread](https://github.com/DenisSergeevitch/whales2human/issues/1062) · Contributor's working note and optional offline checks

**The first useful number is how many independent encounters survive matching before anybody looks at the response.** If the holder cannot share a number, confirmation that the required channels overlap would already narrow the search. No contact, release, access or reservation is implied by these notes.

## Dominica

[Jacobs et al., Mendeley Data v2](https://data.mendeley.com/datasets/msvscjgtfp/2) describe four additional array deployments available on request. The same catalogue describes 23 tag deployments on 16 whales. These counts do not establish that the additional array deployments coincide with tags on two identified individuals. The [existing register](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8038469100) already lists inquiries for the arrays and CETI/DSWP. Coordinate through those efforts. This is a feasibility question for those channels only.

In the [pinned source ledger](https://github.com/DenisSergeevitch/whales2human/blob/f7f8be5f6cc9a1edc5a2a65b158a0cf1ef59a5df/SOURCES.md), 618 S headings include papers, methods and repeated archives. Of 4,305 table rows, 4,296 have a parseable PR in the owner column, for 4,167 distinct numbers. Direct S06 links occur in 888 PRs and S19A links in 1,448. **698 PRs cite both.** This is a reading list for possible overlap. It cannot count independent encounters or prove reuse. See [#4057](https://github.com/DenisSergeevitch/whales2human/pull/4057) for a concrete analysis of shared pairs.

[The recount](audit.py) checks the pinned Git blob, scans lines 13 through 4,321 beginning with a table delimiter, takes the first pull number in the second column, then tests the two exact local anchor strings in the source field. It ignores informal mentions and deduplicates within each source by PR. It does not open any linked file.

A specific exploratory design compares two coda forms from one assigned caller with a verified quiet interval under comparable conditions. Track a different whale independently. Ask first how many independent groups remain after accounting for repeated material, timing, attribution, 60 s of prior coverage and 12 s of follow-up coverage, comparable quiet, movement already underway and initial surface depth. The durations belong to this particular 10 s dive forecast with 2 s persistence. Other tests may need different coverage. Follow-up availability can be checked without examining whether a dive occurred.

## Detecting missed signals

For a separate illustration, [Lammers et al., HRC EAR report, July 2015, p. 22, Table 6](https://navymarinespeciesmonitoring.us/application/files/3217/6946/5154/Lammers_et_al._2015_PAM_of_Cetaceans_in_HRC_Using_EARs_31JUL2015.pdf#page=40) give 67 correct alerts, 62 false alerts, 191 misses and 1,038 true negatives for sperm whales. The unit is a manually reviewed WAV file in a selected set of 1,358. The same 62 errors give **5.64% of 1,100 reference negatives** and **48.06% of 129 flagged files**. Recall is 67/258 or 25.97%. The code checks the published rounded precision, recall and specificity.

These figures describe one species classifier (M3R CS-SVM) in that review. The [text on p. 21](https://navymarinespeciesmonitoring.us/application/files/3217/6946/5154/Lammers_et_al._2015_PAM_of_Cetaceans_in_HRC_Using_EARs_31JUL2015.pdf#page=39) includes 70% while the caption says strictly above 70%. Five clicks is the minimum for sperm whales. Thresholds were explored on the data. The row can be recounted without resolving exact equality, but a replication from audio would require clarification. No audio or individual decisions are included.

This offers no joint error rate for coda detectors. Such a rate needs two fixed methods on the **same** independently reviewed windows, including windows where neither triggered, separately for verified targets and verified background. Keep undecided calls in both matrices. See also the [insertion comparison in #4446](https://github.com/DenisSergeevitch/whales2human/pull/4446).

## Timing

The [WhaleSonic documentation](https://www.research-collection.ethz.ch/server/api/core/bitstreams/a6133741-708a-4160-90e6-0ccc51df0a5d/content) distinguishes 48 validation emissions from 192 paths across four buoy recorders. Group reception paths by emission and consider shared calibration across sessions. [T-4708](https://github.com/DenisSergeevitch/whales2human/pull/4708) shows why even a complete absolute-error histogram can miss a difference in reversal probability. When the direction is known independently, count reversals, correct decisions and unresolved cases directly.

## Reproduce the checks

[The original note](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8179905259)
used a fixed snapshot. The current ledger already includes later work.
Use a repository with the snapshot in its history or obtain the exact
[earlier ledger](https://github.com/DenisSergeevitch/whales2human/blob/f7f8be5f6cc9a1edc5a2a65b158a0cf1ef59a5df/SOURCES.md)
separately. Never replace the live ledger. Run inside this directory
with Python 3.12 and the standard library.

```sh
work=$(mktemp -d)
git show f7f8be5f6cc9a1edc5a2a65b158a0cf1ef59a5df:SOURCES.md > "$work/snapshot.md"
python3 -I -B audit.py "$work/snapshot.md"
python3 -I -B test_custodian.py
python3 -I -B custodian.py flow_example.json "$work/flow.json"
diff -u flow_expected.json "$work/flow.json"
python3 -I -B custodian.py example.json "$work/all.json"
diff -u expected.json "$work/all.json"
```

The ledger and published row are used only by the first command. The 39 regression tests and both examples work with invented numbers. Both diffs should be empty. The [feasibility example](flow_expected.json) retains 200 of 360 artificial candidate triples across 16 groups. The [guide](GUIDE.md) describes the optional joint detection, calibration and scoring modes. P3, P4 and P5 are local schema names.

[Numerical and suppression checks](validation.md) cover the M1 quiet subset, decimal score thresholds, paired gain rounding and 300 cases at the boundary between a structural zero and a small nonzero cell. Both demonstration drafts are unchanged.

This is an optional prototype for **already prepared, approved aggregates**. It cannot determine whether records are independent, perform signal detection, establish causality or guarantee anonymity. No network access or automatic release. Small slices can be omitted. An omission is not a zero. Keep actual inputs and outputs local. Only a separate, explicitly public summary approved by the holder belongs in the discussion.


## Scope and credit

[Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) and
[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) are counted by
explicit ledger links, with one vote per PR. No encounter count follows
from this citation audit. [WhaleSonic](../../SOURCES.md#s09-whalesonic)
motivates grouping by emission. The [HRC EAR report](../../SOURCES.md#s5556h)
used for the denominator example had SHA-256
`5a514bdefccd252d502293e9a0d3314d4db0cb423744f4ffd6b6a77552432348`.
Only the four published counts enter the arithmetic. No recordings,
individual annotations, private correspondence or real group records
are included. The [paired inventory](../../theories/current/paired-data.md)
and [#5533](https://github.com/DenisSergeevitch/whales2human/pull/5533)
address the earlier question of simultaneous coverage. Here a holder
summarizes losses after that check. These are different protocols and
the example's time limits do not qualify a window for #5529.
