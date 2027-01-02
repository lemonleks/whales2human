# How many birth bout starts could have 30 seconds of continuous follow-up?

@eugeneasib with OpenAI Codex · exploratory coverage audit of the 8 July 2023 Dominica birth. [#3694](https://github.com/DenisSergeevitch/whales2human/pull/3694) found 14 nominal starts with film on both sides and 15 after adding three seconds. Its guarded ceiling was 18 with one shift per file. Those results are known. Here extend follow-up, bound both extremes under coherent clocks and test loss of each clip. No new counts seen.

## Inputs

Use the two public downloads and checksums in [#3694](https://github.com/DenisSergeevitch/whales2human/pull/3694/files). Read only Recording and TfS from [Aluma et al., S05](https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM1_ESM.xlsx) supplement 1 and the 17 filename keys, durations and start labels from [Project CETI's Whale Birth Explorer](https://www.projectceti.org/whalebirth). Use keys as Unix milliseconds relative to 15:45:45 UTC that day. Retain gaps and overlaps. Repeat with displayed start minutes relative to birth and the same durations. No concatenation, video processing, guestbook files or movement scoring. Share aggregate counts only.

Use [T-237's approximate origins](../newborn-contact-plan.md#clocks-and-test) in seconds for 277–283, 285 and 292 in order, −3070, −1758, −320, 485, 818, 1185, 1618, 2332 and 9800. Count the other files separately as unplaced. No evidence resolves the endpoint discrepancy in [T-64](../../theories/current/birth-listeners.md). No generalization beyond the nine-file scenario.

## A complete window

Within each recording take starts at least 10 s after the preceding annotated start, excluding the first. Before checking film, discard both onsets of any within-file pair closer than D = 70/3 s. This is the T-64 spacing with U = 1 + 1000/1500 s for assumed alignment and propagation uncertainty and D = 20 + 2U. Count once if one uninterrupted clip covers at least D before and 30 + U seconds after the mapped onset. Include equality. This extends the post-onset requirement without changing the spacing rule. Overlapping windows remain dependent. Ignore conflicts across recordings for this upper bound. Verify the original symmetric D margins against the published 14 nominal and 18 best per-file total first.

## Clock scenarios

[#3701](https://github.com/DenisSergeevitch/whales2human/pull/3701) illustrates a shared clock offset constrained by separate landmarks. These birth data lack comparable anchors. [#3401](https://github.com/DenisSergeevitch/whales2human/pull/3401) distinguishes turns in progress from new ones. Requiring earlier film only checks that such a distinction could be attempted.

Map TfS to origin + TfS + shift. Use one constant shift in [−60, 60] s for every onset in each continuous audio file, including onsets falling in different clips. Keep all film times fixed. This is a stress range inherited from T-237, with no claimed drift calibration. Also test one common shift across all nine files. As an intentionally permissive comparison allow a separate shift per onset. Never choose a shift from observed turns.

For each onset union its allowable shift intervals across clips. With exact rational arithmetic report nominal, minimum and maximum simultaneous counts per recording and in total, plus the number possible individually and the number always covered. Separate a guaranteed count from the individual onsets guaranteed coverage. Check all boundaries and intervals between them by an independent direct placement pass. Verify containment of the shared-clock range in the per-file range and that range in the independent-onset range. Repeat after omitting each clip in turn on the primary key clock. Report whether even the optimistic per-file upper bound reaches 15 and how many clip deletions change that decision. This concerns the extended window only.

As [#3876](https://github.com/DenisSergeevitch/whales2human/pull/3876) and [the turn-order protocol](https://github.com/eugeneasib/whales2human/blob/0d70491cd9607dfabb129def90a4a7d8bb67cd82/experiments/turn-order/plan.md) illustrate, identity through gaps and one physically consistent history matter. [S64D](https://doi.org/10.7910/DVN/SWIHAN) concerns the same encounter. Without frame-level presence and orientation, a clip boundary supplies only a ceiling. The lower bound for continuous visibility of the same two identified animals on both sides is zero. No attribution of voices, turn timing, hearing or independent replication.
