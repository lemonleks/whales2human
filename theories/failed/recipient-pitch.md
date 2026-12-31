# T01 · Does a fast opening predict a lower pitch five seconds later?

**Retire this forecast on these recordings.** Adding the other voice's tempo
reduced the average error from **6.386° to 6.147°**. Holding the wearer's
pitch constant did better at **5.811°**. Nearly half of all local shifts of
the tempo labels matched or beat the observed gain. A positive association
on a few dates is still possible.

This is an exploratory test of [dive intentions](../current/dive-intention.md)
using [S01](../../SOURCES.md#s01-dominica-dialogues) with
[S06](../../SOURCES.md#s06-depth-and-posture). It asks about a *potential
recipient*. [W02](../../discoveries/dive.md) asked about the caller.
[F02](descent-command.md) found that posture could change before depth.
[PR #1](https://github.com/DenisSergeevitch/whales2human/pull/1) and
[PR #2](https://github.com/DenisSergeevitch/whales2human/pull/2) examine
later depth outcomes in the same archive. Related checks address
[orientation](https://github.com/DenisSergeevitch/whales2human/pull/13),
[paired descents](https://github.com/DenisSergeevitch/whales2human/pull/14),
[acceleration](https://github.com/DenisSergeevitch/whales2human/pull/18),
[role assignment](https://github.com/DenisSergeevitch/whales2human/pull/21)
and roll ([#31](https://github.com/DenisSergeevitch/whales2human/pull/31),
[#32](https://github.com/DenisSergeevitch/whales2human/pull/32)).
This test measures signed pitch change at five seconds. The development
dates overlap across analyses. No fresh replication is claimed.

**Tried on planted answers, 25 December 2026:** this test [mostly rejects the idea even when every whale answers with a move of ordinary size, so the rejection reads as "not shown"](../current/which-no.md) ([#2818](https://github.com/DenisSergeevitch/whales2human/pull/2818)). The result below is unchanged.

## What did the wearer do?

One second after the first click reached the tag, predict how far the
wearer's nose angle will fall in the next five seconds. Compare five clicks
in **under half a second** with five in **half a second through one second**.
Subsequent clicks do not define the cue. The target is signed change in
degrees, positive when pitch falls. A tiny fall also counts in the descriptive
fractions. We scored the size and direction of the change together.

| March 2015 | Lower after fast | Lower after slower | History MAE | With tempo | Gain | Gain if date omitted and refitted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 3/6 | 12/22 | 5.644° | 5.434° | +0.210° | −0.014° |
| 19 | 1/2 | 2/2 | 5.224° | 5.237° | −0.014° | +0.194° |
| 26 | 4/4 | 1/4 | 3.704° | 3.341° | +0.363° | +0.042° |
| 31 | 1/1 | 1/1 | 10.971° | 10.576° | +0.395° | +0.198° |
| Counts / equal-date errors | **9/13** | **16/29** | **6.386°** | **6.147°** | **+0.239°** | **−0.014° to +0.198°** |

The raw difference is about 14 percentage points. Only March 26 had a higher
fraction after fast openings. Of the 25 lower endpoints, 14 started below
horizontal and 11 ended above it. **Zero** went from level or above to below
horizontal between the two endpoint medians. A momentary crossing between
endpoints is possible. These observations cannot establish the start of a dive.

## Can another explanation do as well?

The [first commit](../../experiments/recipient-pitch-plan.md) fixed the
prediction, model and failure conditions. We screened seven development
dates and held out each of the four contributing dates in turn. The
[six spent dates](dive-state.md) stay out. Each date has equal weight in
the mean absolute error (MAE), even March 31 with just two cases. Fits
use the remaining events, with training-only standardization and ridge
penalty 10. Both models see the wearer's depth, pitch, recent changes,
minimum pitch, fraction of time shallow and counts of recent annotated
starts from both sides. Only the second gets the fast bit. Current
posture can already reflect the opening, so this asks about *additional*
predictability one second in. Shared activity and unmeasured caller motion
remain alternatives.

- **Direction and size.** All four fitted coefficients favored downward
  rotation after fast openings (+0.831° to +1.653° per fast bit). Adding
  tempo improved 28 event errors and worsened 14. The gain of 0.238734°
  missed the preselected 0.25° margin. Removing March 2, which supplied
  28 of 42 cases, erased even that gain. Four dates give little precision.
- **Wrong signal at the right time.** Rotate just the fast labels within
  each tag's consecutive 120 s bins from file zero, retaining the entire
  order up to a circular shift. Keep the actual prediction times, movement,
  local tempo counts and outcomes fixed and refit both models. Eight of
  18 bins had both labels (24 movable events). The 999 planned right
  shifts, drawing once per mixed bin per iteration in time order, changed
  10.52 labels on average. 499 matched or beat the observed gain, giving
  (499 + 1) / 1,000 = **0.500**, above the 0.05 gate. Enumerating all
  shifts afterwards gave **1,788/3,600** and a mean gain of **0.321°**.
  Many labels stay fixed. This is a local comparison with limited power.
- **Timing and overlap.** The backwards control was worse with tempo.
  Removing other marked clicks in the first second also erased the forward
  gain. This subset has only six fast openings and two mixed dates.
  Selecting clean openings before applying the spacing rule gave the same
  direction. 14 of the 22 overlaps include the wearer's own marked clicks.
- **Tags and clocks.** Substituting the last available instrument per date
  left a small positive gain. This changes both listeners and coverage.
  The [follow-up checks](../../experiments/recipient-pitch-checks.md)
  include a favorable result one sensor sample earlier. That alignment
  loses row 2218, leaving one March 31 case with a quarter of the score's
  weight. Even then 973/1,800 shifts did as well. No alignment was picked
  on this evidence.

  *Added 30 December 2026 by @egbred, audit by @sergey-nechaev
  ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
  with the [drifting posture put
  right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
  the gain with the last available instrument is gone, −0.065° instead of
  +0.165°. The forecast stays retired: with the planned tags it gains
  0.17° where 0.25° are asked.

| Test | Events | History MAE | With tempo | Gain |
| --- | ---: | ---: | ---: | ---: |
| No interleaving, same retained events | 20 | 4.774° | 4.812° | −0.038° |
| Rotation from 10 to 5 s before decision | 42 | 5.078° | 5.285° | −0.207° |
| Alternate tag selection | 55 | 8.460° | 8.295° | +0.165° |
| Earlier by 0.1 s, diagnostic | 41 | 6.774° | 6.129° | +0.644° |
| Later by 0.1 s, diagnostic | 42 | 6.328° | 6.110° | +0.218° |
| Remove interleaving before spacing, diagnostic | 27 | 7.610° | 7.796° | −0.186° |

## Audit trail

In the first available S06 launch tag per day, 13,973 clicks formed 2,491
marked calls including 966 wearer calls. Screen 1,525 non-wearer starts.
In order, exclude 883 without five arrivals by decision, 50 competing
starts, zero further possible echo prefixes, 54 click collisions (including
five within a row), 15 without sensor coverage, 291 outside 0–20 m, 154
already moving or tilted beyond the limits, and 36 within six seconds of an
accepted decision. This leaves **42**. No 2014 date contributed a primary
case. We do not count absent annotations as silence.

The Sharma team used acoustic properties including arrival direction,
channel delay, spectrum and pulse spacing to distinguish focal and other
calls ([S01 methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC11076547/)).
We used W02's local wearer convention and treated the others as possible
callers. All 42 openings have a unique non-focal match in the
[S19A Assayag table](../../SOURCES.md#s19a-retagged-deployment) within 2 ms of the
start and each gap on the same tag. This checks coding on shared material.
Two primary prefixes also match another tag that day within 2 ms per gap
(2202/2490 and 2218/2506, offsets about −1,449.67 s). Both copies have
non-wearer labels. No second view enters the same score. We cannot verify
individual senders, echoes, direct travel paths, actual hearing or the
absolute sensor clock from these annotations. A role can pool animals.

**Counterexamples.** In S01 row 1304 (header = 1), a fast opening with
no interleaving preceded a lift from −6.52° to −1.23°. Adding tempo
increased error from 3.38° to 4.61°. Row 2218, a slower opening, preceded
a fall from −9.05° to −16.47°. The wearer was already tilted despite
passing the gate. All increased-error rows are 830, 836, 843, 856, 894,
901, 923, 926, 930, 1304, 1315, 1868, 1907 and 2218.

[Replay every prediction](../../experiments/README.md#recipient-pitch).
An independent implementation used decimal arrivals, a sorted click
index, separate window medians and augmented least squares. It matched
all primary rows, rotations and predictions to eight decimals, and the
exhaustive shift count. The independent clean screen initially excluded
overlap before spacing (27 cases). Filtering the 42 retained cases
instead reproduced the 20-case check. Both results are above.

**Next test.** Seek existing independent
paired-tag encounters with verified time alignment, sender motion and
enough level recipients to test sustained downward crossings. Freeze that
outcome on new dates. Keep [T01](../current/dive-intention.md) open.
