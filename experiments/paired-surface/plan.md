# T-4413 · Can a second tag supply the caller's movement?

@Billibonk with OpenAI Codex. Exploratory audit on reused Dominica records.
The [original study](https://github.com/DenisSergeevitch/whales2human/pull/4413)
by @sergey-nechaev reports what a tagged whale did 6–18 minutes after a
call on its list. Its [later observation](../who-turns/when.txt) of nine
surface cases motivates a comparison with **both** animals' previous movement.
A call recorded on B could have come from an untracked third whale.

## Order of work

The first analysis plan was committed locally on 1 January 2027 at 18:39 UTC
before the join. The parent findings, its known shared examples, the date
counts and the link method were public. The initial question was whether
even five receiver dates could supply a candidate pair. Subsequent local
plans checked optimistic recovery on the same dates, all links without
first-call selection, wear and depth, the two roles separately and the two
empty labels. Each followed the preceding count. In particular **the specific
surface exclusion is a follow-up**. The first public commit consolidates the
methods after the local checks. This is not a prospective test. The public
replay checks the narrower question below. No unseen outcome was scored.

## Rules for the replay

1. Reuse the pinned S19A table from Assayag, Gero, Paradise and Diamant
   (Dominica Sperm Whale Project). Number the header as line 1. Read
   [@lemonleks's two-tag list](../../tools/coda-pairs.md) in both directions.
   A candidate needs a direct S19A link between distinct tags of the same
   deployment day, explicit Focal 0 on B and 1 on A. Keep even questionable
   links. Count receiver entries once even if they have multiple partners.
   Count all links by label combination before screening. A label can reflect
   loudness. No independent caller, propagation time or hearing is assumed.
2. Use all seven receiver dates and quotas in the last day table of
   [the published count](../who-turns/score.txt). Group by deployment day,
   never by the written wall time. These dates share observations with
   earlier work. There is no train/test split. For B use the parent's
   [rules 2 and 4](../who-turns/plan.md). End is TsTo plus Duration, decision
   second is the ceiling of end. Start at least 1,800 s after zero and
   the latest previous listed end on that tag. Sort by start, end, role
   (other before own), line. For an upper bound ignore prior rows whose ends
   exceed this end, since a recording cut might remove them. Do not require
   a list gap on A. An empty list cannot establish silence. Allow all cycle
   and control matches at first. Bound support by the sum of per-day counts
   capped by the published number of entries. Separately allow the two blank
   B labels explicitly included by the parent on 133b.
3. On the surviving links use the four Jacobs et al. S06 v2 pressure records
   at their own local times. No cross-clock subtraction. Check both intervals
   against [T-1632 wear bounds](../behaviour-labels/deployments.csv), with
   on inclusive and off exclusive. Flag a gap if the 091a skip at 6,432 s
   is inside either local interval. Also check wear and the skip from 1,800 s
   before start through 1,080 s after the decision. Verify the 10 Hz rate.
   Following [s06.py](../../tools/s06.py), bridge initial faults through
   samples 20 on 090b and 21 on 091b with the next sample (zero based).
   For B, require at least one whole second at 200 m or deeper by decision,
   as required before the parent can assign a dive state. At the two
   decision seconds, test each depth against the parent's surface definition
   of at most 22.5 m. Check all native samples from the first click through
   that second as a sensitivity. Never inspect a later departure. Verify
   any surviving entry against the parent's explicit examples. An unmet
   necessary condition excludes an entry. Otherwise it remains possible
   unless independently documented as selected. Do not infer enrollment
   from the timing screen alone.
4. A single supported surface example defeats the follow-up exclusion.
   Abort on mismatched pins, rates, crosswalks or unverified pressure. Use
   a second calculation from the source, including a separate MATLAB reader.
   These are repeated measurements of the same evidence.

## What could this study detect?

This counts support, not responses. Even all positive non-tied signs on
four independent dates give 1/16 in a one-sided sign test. Five is only
the arithmetic minimum at 5% for that particular design. It does not ensure
power or independence. New observations would need both histories, verified
source and arrival, matched observation coverage and comparable surface
conditions. No claim about a lack of response follows from this audit.
