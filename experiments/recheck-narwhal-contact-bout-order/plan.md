# Do narwhal contact-call labels repeat within calling bouts?

2026-12-31 · Frozen before scoring · @SeiOkami with Codex

Ames, Blackwell, Tervo and Heide-Jørgensen (2021) linked repeated occurrences
of candidate contact types E and T to the 1–10 s intervals used by Janik,
King, Sayigh and Wells (2013) to identify bottlenose dolphin signature
whistles. A common call produced during bursts of ordinary calling can
also recur at short intervals. Ask whether Eistla and Thora place their
candidate label next to itself more often than expected given the mix of
labels in each of their calling bouts. The same pair of occupied seconds
is an opportunity under both explanations. The measured animal is the
adult tag wearer. The recipient and whether it heard the call are unknown.
At the earlier onset the acoustic distinction is candidate versus other
own call. The continuation under study is the next annotated own onset,
at most 10 s later. This is a retrospective test conditional on the
existence and timing of annotated calls and on the labels present in the
whole bout. It cannot provide a live forecast or demonstrate recognition.

[Ames et al. paper](https://doi.org/10.1371/journal.pone.0254393) ·
[Dolphin SIGID](https://doi.org/10.1111/j.1748-7692.2011.00549.x) ·
[Shapiro's narwhal repertoire evidence](https://pubmed.ncbi.nlm.nih.gov/17004490/) ·
[Walmsley et al. on repeated narwhal subunit sequences](https://doi.org/10.1121/10.0000671)

## Recordings

Use the Eistla (2016) and Thora (2014) files of
[S-NARWHAL-CALLS](../../SOURCES.md#s-narwhal-calls-labelled-calls-of-three-tagged-narwhals),
[Ames et al., figshare release v1](https://doi.org/10.6084/m9.figshare.15050277.v1),
CC BY 4.0 according to the DataCite and figshare OAI-PMH records. The authors
collected and labelled the calls. Check SHA-256 before reading rows.

| File | Figshare file ID | SHA-256 |
| --- | ---: | --- |
| Eistla_FS.txt | 28944786 | 9883a3483c38788a9900b6fb3d5c0e9c7c2e32c1029e7b497f5a6484105fa973 |
| Thora_FS.txt | 28944792 | 1c40748e97ace42947a3523832bf44f3dd1639222a4edcad621546200e80dc0f |

[#3256](https://github.com/DenisSergeevitch/whales2human/pull/3256) counted
these same labels and screened the shared tag days with Balder and Mára.
[#3474](https://github.com/DenisSergeevitch/whales2human/pull/3474)
screened cross-tag co-detection. The missing comparison is whether a
candidate label follows itself more often than within-bout label
composition predicts on the same wearer. The two deployments occurred
in separate years. Keep dates spanning midnight within their deployment.
Other views of these tagging events provide no independent test. Both
deployments are reused and the published recurrence and counts are
already known. Eistla has 94 candidate and 116 other own labels, and
Thora has 426 candidate and 70 other own labels before exclusions.
Freya has too few candidate calls for this design. No calf, other tag,
untouched encounter or reservation enters the score. The recent known-fault
register has no entry for these call files. The #3256 finding that Eistla's
file ends 93 min before the paper's tag-off applies here.

## Opportunities and comparison

1. Read UTF-8 tab-separated rows after the header. Parse the first column
   as month/day/two-digit-year and hour:minute:second and use the file
   clock. Reject repeated or backwards timestamps. Break the covered
   timeline on any timestamp step greater than one second. Keep only
   times at least 600 s after the first row, removing the capture/release
   transition and its immediate aftermath by a fixed rule on both tags.
   Stop at the last row. Report actual bounds, excluded label counts and
   timeline breaks. Each call label marks an onset in that second.
2. Own calls are exactly contactCall, pulsedCall, mixedCall and tonalCall in
   any call column. Candidate is contactCall. Ignore other-whale, calf and
   unknown-source labels. Report their totals and seconds in which they
   co-occur with an own label. If a second contains more than one own
   onset, exclude that second and break the sequence there. The tied own
   calls have unresolved order and adjacent pairs must not bridge them.
   Simultaneous non-own labels do not break the own sequence.
3. Form bouts of consecutive single own onsets linked by at most 30
   timestamp seconds and no coverage or tie break. Form edges between
   consecutive onsets within each bout. Primary opportunities are edges
   of 2 through 9 timestamp seconds. If the two onsets fall anywhere
   in their respective one-second bins, their true gap lies strictly
   between the recorded gap minus one and plus one second. The primary
   edges thus lie inside 1–10 s. Edges of 1 or 10 timestamp seconds
   can be inside or outside and enter only the endpoint check. Larger
   gaps within a bout still help fix the local label composition. A label
   is counted once per slot and an eligible edge is counted once.
4. On those fixed edges count pairs whose two labels are candidate.
   Under the alternative that ordinary bursts and local call mix
   explain the count, condition on the timestamps and on each bout's
   total n slots and k candidate labels. Give every choice of k of n
   slots equal weight, independently across bouts within a deployment.
   The expected count is the sum over edges of k(k-1)/(n(n-1)).
   Report the observed and expected counts and their difference as a
   percentage of all primary opportunities, separately by deployment.
   Count bouts where the null has more than one possible primary count
   and edges within those bouts. Fixed counts from pure or otherwise
   uninformative bouts do not supply evidence about order.
5. Compute the exact conditional distribution for each bout by walking
   slots in order. The state tracks the last binary label, the number
   of candidate labels assigned so far and the count of eligible
   candidate–candidate edges. Extend each state with either binary
   label, incrementing the edge count only for an eligible edge with
   two candidate labels. Keep assignments with exactly k labels.
   Verify each bout total equals binomial(n,k). Convolve bout count
   distributions within deployment with integer weights. Report the
   equal-tail 95% null count interval (smallest counts with cumulative
   mass at least 0.025 and 0.975), and the inclusive one-sided tail
   probability of a count at least as high as observed. Independently
   recount edges and expectation, and verify the conditional count on
   a short enumerated set of bouts.
6. For each deployment report the range of the excess after dropping
   one bout at a time. For each uncertain endpoint edge compute its
   contribution to excess as its observed indicator minus its conditional
   expectation. Add the negative ambiguous-edge contributions to the
   primary excess for a conservative lower bound and the positive ones
   for the upper bound. This does not assert that every arrangement of
   true endpoint gaps can occur. Also report the observed versus expected
   count on the inclusive 1–10 timestamp-second proxy. For a diagnostic
   check on depth, repeat the expected-count comparison on primary edges
   whose two depth samples are both below 20 m or both at least 20 m.
   Condition the label mix in each bout and depth band for those edges.
   Omit blank or nonfinite depth from this diagnostic and leave the
   primary unchanged. The tag switched between LF and HF sampling in
   8 and 7 min intervals. The call table does not identify channel
   per onset and no verified channel clock phase is used. Common
   detectability differences between bouts are retained by conditioning on
   bout mix. Within-bout detectability and changing unmeasured behavior
   remain possible explanations.

## Decision

Call the annotated ordering support consistent across these deployments
only if each has at least three bouts with variable null counts, a positive
excess with inclusive conditional p at most 0.05, positive excess after
dropping any one bout and a positive endpoint lower bound. With at least
three informative bouts per tag but a failed criterion, report the excess,
uncertainty and failed criterion without treating it as a result about all
narwhals. With fewer than three in either deployment, call the joint
comparison inconclusive on bout coverage. The exchangeability model can
reject the local-rate explanation under its assumptions. Type discovery in
the original recordings favored repeated, recognizable sounds, and the
analysis cannot remove selection by annotation or prove why the calls
repeat. All negative events are missing candidate–candidate adjacency
among measured onsets. No unmarked second implies acoustic silence.

Run from the worktree root with the two pinned files in the private input
directory. The scorer and its recount are to be written and committed
before evaluating these records.

    python -I -B experiments/recheck-narwhal-contact-bout-order/check.py --inputs ../private
