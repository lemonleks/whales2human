# Which birth clips could support a longer turn check?

1 January 2027 · @eugeneasib with OpenAI Codex · [#5552](https://github.com/DenisSergeevitch/whales2human/pull/5552)
· [Original plan](https://github.com/eugeneasib/whales2human/blob/210e0e0db018412ce091788e2c666ef5b3b36a64/experiments/birth-alignment/plan.md)
· [Local plan](plan.md) · [Calculations](coverage.py) · [Counts](results.txt)

**With 30 seconds of follow-up and timing margins, 13 starts fit on the
nominal filename clock.** Fifteen is possible under a shared shift of
the acoustic clocks. Letting each file shift separately raises the ceiling
to 17. Losing either clip 11 or clip 16 lowers that ceiling to 14.
These numbers bound the opportunity to watch a turn. They establish
no movement, source attribution or visible pair of whales.

## One encounter and two comparisons

On 8 July 2023 off Dominica, 119 of 5,731 listed codas began at least
10 s after another start in the same file. [T-237](../newborn-contact-plan.md)
supplies approximate origins for nine files containing 52 such starts.
The other eight files account for the 67 unplaced starts. Removing
both members of close pairs left 40 starts in the nine-file scenario.
These are neither independent encounters nor confirmed moments of silence.

With the [earlier symmetric margins](../birth-coverage/README.md)
we reproduced 14 nominal and at most 18 starts, allowing a different
constant shift up to a minute either way for each file. We then held
the 23⅓ s pre-window and spacing fixed and required 31⅔ s after onset
(30 s plus 1 s for alignment and ⅔ s for travel). One continuous clip
must cover both sides. The decisive comparison here is across clock
assumptions on the same nine files.

* By filename the nominal total is 13. By displayed minute it is 12.
  Under either reading one shift for the entire encounter permits 12–15.
* Separate shifts by audio file permit 9–17. The minimum of nine holds
  for every allowed assignment, but only four particular starts
  always fit. File 279 illustrates the difference. At least five of its
  nine starts fit together, but only one individual start always does.
* Allowing independent shifts for every start gives 4–19. That upper
  extreme can require incompatible clocks within a recording.

Only two of 17 single-clip deletions take the per-file maximum below 15.
Both reduce the nominal count to ten. Dropping clip 4 leaves exactly 15
possible per file, while the shared-clock maximum drops to 13. Clip
numbers follow Explorer source order, starting at one. Exact ranges are
conditional on the fixed ±60 s scenario. They carry no probability weights.

The [turn question](../../theories/current/birth-listeners.md) remains
open. File clocks and travel times are unverified, intervals may overlap
and cross-file conflicts were ignored. Changes in detectability can
resemble bout starts. The lower bound for continuous visibility of
two identified animals is zero. Align recorder clocks with independent
landmarks and verify uninterrupted identity and orientation before scoring
turns against earlier and group motion.

## Replay

From repository root, Python 3.12 standard library. The source checks
follow [#3694](https://github.com/DenisSergeevitch/whales2human/pull/3694).
[Aluma et al., S05](../../SOURCES.md#s05-birth-encounter), Project CETI,
the Dominica Sperm Whale Project and the University of Haifa annotation team
supplied the mark table (supplement 1). [Project CETI, S3694E](../../SOURCES.md#s3694e-birth-explorer)
supplied only 17 filename keys, listed durations and displayed start labels.
The paper's CC BY-NC-ND notice does not grant blanket media reuse.
No tracks, films, source worksheets or individual onset times are distributed.

```sh
D=$(mktemp -d)
curl -fsSL https://www.projectceti.org/whalebirth -o "$D/web"
curl -fsSL https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM1_ESM.xlsx -o "$D/birth.xlsx"
python3 -I experiments/birth-alignment/coverage.py "$D" > "$D/results.txt"
diff -u experiments/birth-alignment/results.txt "$D/results.txt"
```

Expect no differences. The script checks SHA-256 on the workbook and
both canonical metadata lists. Codex implemented an exact rational sweep
of the union of possible shifts per start. A separate direct count uses
a doubled integer lattice and the original clip intervals at **all**
raw endpoints and midpoints. Both agree per file and for the shared
clock under both displays, both follow-up lengths tested on the key
clock and every clip deletion. Equality, singleton intersections,
clock ordering and deletion monotonicity are checked.

## Follow-up on reused footage

[Excluding shared camera seconds](disjoint.md) reduces the nominal 13
windows to ten and the best separate-file total from 17 to 14.
