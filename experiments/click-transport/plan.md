# Keeping identities when paired click lists change

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Follow-up to [the review on T-770](https://github.com/DenisSergeevitch/whales2human/pull/770#issuecomment-8187172644)
and [T-4592](https://github.com/DenisSergeevitch/whales2human/pull/4592).
I read the comment, the sample selectors and the amendment code.
A first independent count on these same files has already run.
This is an exploratory check of a data migration. No new dates,
inference about source identity or online forecast.

## What is already known

The published selection has 156 and 226 paired marks in two
exchanges on sw15_090a and sw15_090b. In the latter 70 have a
wearer credit on A. Removing duplicate clicks yields the review's
228 and 71. Its two additions occur at new zero-based positions
61 and 177. Of the 226 earlier pairs, 16 also change a within-row
ordinal and an arrival reading by up to about 4.81 µs.

With the full split and freshly rebuilt row links, my first count
instead found **237 and 71** with both sets of start times. Two
links previously sharing line 2452 appear to contribute nine more
pairs when the parts get separate lines. The earlier rank rule
then identifies 13 of 226 old pairs. The first exchange still has
156. These preliminary results used exact decimal times, both
endpoints, one-to-one elapsed matches and a same-tag neighbor
veto as in the [published selector](../direct-coverage/marks.py).
They used an independent reconstruction of retained ordinals to
follow the original clicks. The checks below could overturn them.

## How to try to disprove the discrepancy

Use the S19A digest in the published selector and the T-4592
versions from [9e9b5eaf](https://github.com/sergey-nechaev/whales2human/tree/9e9b5eaf65ec86cfd3a466a3d534e61078825874/experiments/s19a-rows).
Rebuild the 090a/b row links with the repository program on every
version. Contrast holding the published row links fixed, when
row numbers are preserved. Verify correspondence with the full
catalogue computation. Test inserting split rows in position as
a row-order control. Check whether cutting 2452 alone reproduces
the nine extra pairs and keeping it intact removes them. Separate
the effects of deleting repeats on 2197 and 2459. Trace link
degrees, ambiguous candidate edges and the neighbor veto. Compare
the two start clocks and check for changed credits or times.
Require a second implementation using the published selector rules
to agree on every retained reading and row, or report the mismatch.

## Can paired times transfer the old selection?

Link an old pair to a new one within the same two deployments and
exchange when **both** recorder times separately agree to within
1 ms inclusive. Keep only a unique partner in each direction.
Neither ordinal, physical line nor rank enters the match. Compare
the resulting mapping against original click lineage from the
repair rules. Require all old pairs to be recovered, no collisions,
lost or extra old identities and agreement on both versions of
the split clock and on the row-order control. Count new pairs
separately. Repeat with equality and 10 µs. Include synthetic ties,
boundary cases and a displaced reading. Do not resolve ambiguity
by choosing the nearest time. Do not export raw observations.

## Consequences for the programs

Audit the references in T-3495, T-3808, T-3437, T-3387, T-3389,
T-3461, T-3444, T-3489 and T-3379. Distinguish ranks, row labels,
within-row positions, fitted coefficients and sample-size guards.
Where inputs are present, replay local copies of published selectors
and quantitative checks with explicit pins, dimensions and identity
references changed for the new versions. Preserve all substantive
checks and report unresolved cases, especially where adding rows
requires a new witness or selecting different observations.
Compare a counts-only change as a control. Never silently reuse
a different ordinal after a row repair. No edits to those studies.

A changed or rejected old certificate does not refute the underlying
claim. A successful transfer must still run the scientific checks
with the **new** measurements. Correspondence is a claim about
table entries. It cannot identify reception paths, audibility,
an emitter, an intended listener or a reaction.
