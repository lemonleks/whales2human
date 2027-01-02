# Does a follower looking up forecast whether the giver yields the floor?

T-1533 human methods follow-up · @SeiOkami with OpenAI Codex · 2026-12-24

In Map Task dialogue, predict whether the giver speaks first after a pause. A silent follower looking up from their map should reduce giver-first starts, especially when the giver was already looking up and eye contact was allowed. The rival is preparation for a shared route step or turn boundary, which can change both people's gaze and speech. Match opportunities on the two speakers' speech histories, prior gaze and task time. Gaze direction marks a possible visual opportunity. The study tests human turn allocation.

## Input

Use the [S1533M Map Task release](../../SOURCES.md#s1533m-map-task-dialogues), Anderson et al. (1991), NXT v2.2 by Jean Carletta, Amy Isard and Colin Matheson, CC BY-SA 4.0. Require ZIP SHA-256 `d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416` and the included license. Read both role files in `gaze` and `timed-units`, the gaze ontology, and `maptask-corpus`. Verify roles against corpus pointers. Use all 46 dialogues with both gaze tracks. Keep the route-and-participant components (q3, q7) and (q4, q8) intact and verify disjoint participant and map pointers across components. All dialogues are reused. Before registration, we inspected the schema and counted raw gaze transitions without joining them to speech. There is no training or independent holdout. Publish credited aggregates and original code. Keep event-level data private.

## Clock and forecast

Use exact decimal seconds and half-open intervals. An alphabetic `tu` with positive duration is a word. Positive-duration `tu`, `sil` and `noi` establish speech coverage; merge gaps of at most 0.10 s. Count zero-duration records and ignore them. Reject nonfinite, reversed or negative source times. Require both streams covered from issue minus 4 s through issue plus 1.50 s. Report missing follow-up separately. No gaze gap, off-camera mark or overlap is usable. A gaze interval is valid only with one known type pointer.

At grid time `t = k × 0.25 s`, the latest completed word must be the giver's alone, ending 0.25–2.00 s earlier. Neither stream may have a word or noise spanning that end into the pause or starting after it through `t`. At both roles' half-open boundaries use the state beginning there. In `[t−0.50, t−0.25]` the follower must be continuously down. From that point through `t`, expose exactly one down-to-up change in `(t−0.25, t]`, or use continuous down as control. The giver must be continuously up or continuously down throughout `[t−0.50, t]`. Changes, gaps, off-camera states and overlaps in this window make the giver state ineligible.

Score the first annotated word onset in `(t, t+1.50]` for each role. Giver first scores 1, follower first or neither scores 0; also report the four raw categories including ties. If both first onsets are within 0.10 s, score a tie as 0.5. Evaluate worst-case tie assignments to each signed contrast separately. Repeat the full procedure shifting follower gaze timestamps by −0.10 s and +0.10 s, leaving speech and giver gaze on their original clocks. Validate source times before shifting and clip shifted intervals at zero. These are sensitivity offsets. Source audio, video and hardware synchrony are unavailable.

## Matched comparison and decision

Within dialogue and giver gaze state, visit exposed issues by increasing time. Match each to a control within 60 s and within 0.25 s in time since giver word end. Never reuse an issue or overlap any selected issue windows `[t−0.50,t+1.50)` in a dialogue, including across strata and between the members of a pair. Rank eligible controls lexicographically by absolute difference in pause age, summed absolute differences in the two roles' word-onset counts over `(t−4,t−0.25]`, difference in pause-start follower down age, elapsed-time difference, and earlier issue time. Measure down age at `t−0.25` from the start of the contiguous down run, truncated at 4 s. Build all pairs without reading word outcomes. Report coverage and matching losses and covariate balance.

Use only dialogues with a pair in both giver gaze strata. Average exposed-minus-control scores equally across pairs within each dialogue and stratum, then equally across those dialogues within a component, then equally across the two components. The primary difference is in eye-contact trials with giver up. Subtract the giver-down difference from it to test selectivity. Require, per component, at least five included eye-contact dialogues and ten pairs in each stratum, with at least five clear giver-first and five clear other outcomes pooled across pair arms per stratum. Otherwise report insufficient support without scoring gains. Apply the same gate at each clock. For a positive-control pass, require an equal-component giver-up difference of at most −5 percentage points and a negative selectivity difference, both negative in each component and robust to tie assignments, both shifts, and omitting each included dialogue in turn. Report component estimates and leave-one-dialogue-out ranges as descriptive uncertainty. Supported failure of any criterion retires this specified rule.

Run the same match separately where eye contact was unavailable. If each component has at least three such dialogues with both strata and five pairs per stratum, a same-direction selectivity at least as large as in eye-contact trials fails the visual-access check. Below this floor report the control's coverage and leave visual access unresolved.

[#2433](https://github.com/DenisSergeevitch/whales2human/pull/2433), [#2449](https://github.com/DenisSergeevitch/whales2human/pull/2449) and [#2346](https://github.com/DenisSergeevitch/whales2human/pull/2346) predict follower questions, denial targets and pen starts. Here role-specific movement precedes the original giver's turn decision. [#2374](https://github.com/DenisSergeevitch/whales2human/pull/2374) and [#2469](https://github.com/DenisSergeevitch/whales2human/pull/2469) concern human nods. The test concerns map-directed gaze and possible visual access. It supports no extrapolation to whales.

Python 3.11, standard library, single thread. Rebuild issue features from prefixes truncated at issue, with future coverage held fixed. Independently reconstruct eligibility, matching and scores. Keep a private audit of pairs, disagreements and misses.

~~~sh
python -I -X utf8 experiments/maptask-look-up/score.py --input MAP_TASK_ZIP
python -I -X utf8 experiments/maptask-look-up/check.py --input MAP_TASK_ZIP
~~~
