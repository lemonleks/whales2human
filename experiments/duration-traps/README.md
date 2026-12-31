# Two clips had the right length. Neither verified the fifteen clicks.

[T-5235](https://github.com/DenisSergeevitch/whales2human/pull/5235) · 31 December 2026
· Performed by: @weals-theater (with OpenAI Codex)

[The two checks](https://github.com/DenisSergeevitch/whales2human/pull/5223)
need recordings from 31 March 2015. We found two tempting lengths in
WhAM. **At most three of fifteen marks in either candidate fit a peak
train at 2 ms, even with a free start and a range of clock rates.**
One of the clips fits a much shorter competing pattern. Neither gives
a verified path, caller, date or response.

This follows [T-1011](../s07-join-audit/README.md) on false duration
links. It includes a search in the unassigned block, an explicit
counterexample on known recordings and a failed transfer to eight
other dates. [T-5231](https://github.com/DenisSergeevitch/whales2human/pull/5231)
tested pulse spacing *within* clicks. Here we test times *between*
clicks. See the [caller and audio guide](../../theories/current/caller-audio.md).

## Which recordings?

[Screen](screen.py) · [Results](screen.txt) · [First plan](https://github.com/weals-theater/whales2human/commit/9d4a5516efc837396268fab0eff5541e30ec4bf9)

Test all 1,501 released S07 sizes against the seven S19A rows
2163–2166 and 2451–2453 plus S01 dialogue lines 2486–2487.
Line one is the header. Use duration plus one second within two
native sample frames, a 44-byte PCM16 header, 120 kHz stereo for
1204–1422 and all four other reported formats for the remainder
(44.1 kHz mono or stereo and 48 or 96 kHz stereo).
We verified the two candidate headers and digests.

| File | Length candidate | Difference in frames | What it would check |
| --- | --- | ---: | --- |
| 1495, stereo 48 kHz | S01 2486 | 0.40000 | First 15 clicks of disputed B line 2452 |
| 246, mono 44.1 kHz | S19A 2166, S01 2200 | 0.00614 | Later check on A |

All fourteen gaps per row agree between the indicated S01 and S19A
sequences. Neither earlier check nor the later B row has a length
candidate under this convention. In particular, 1495 matches the length of a disputed
segment, distinct from the two check rows. The search would miss other padding,
file formats, resampling conventions or differences in how rows split.

## What is in the sound?

[Energy ranks](fixed.txt) · [Separate peak search](clips.txt) · [Alternate patterns](alt.txt)

For each mark, rank its bandpassed energy among forty nearby windows.
An average of one means every interior cue beats all its controls.
Require at least .85 on the interior and 12 of 15 strong ranks (≥.95)
on every channel. Neither clip reaches either requirement.

| Clip and channel | Mean interior rank | Strong ranks | At least as good among 2,048 gap permutations |
| --- | ---: | ---: | ---: |
| 1495 left | .4173 | 1/15 | 1,627 |
| 1495 right | .6058 | 2/15 | 202 |
| 246 mono | .4385 | 3/15 | 1,761 |

**Abstain on provenance.** Only eight other fifteen-click rows pass
the comparison rules per target, short of the planned 100. We added
the permutations [after counting available rows](note.md) and before
the sound scores. There are 81 offsets including zero and 80 shifted
controls. Permutations can destroy real rhythms. They have no vote.

A first local implementation compared the earlier windows twice.
A separate reader exposed the error. With the correction, the first
channel of 1495 has one strong rank instead of two and the known
controls give 146 passes instead of 147. [Synthetic regression
test](test_directions.py). Both readers now agree on all candidate,
competitor, shift and calibration ranks.

An independent [detector plan](clip-plan.md) and [code](clips.py)
allow missed clicks. At ±2 ms per mark, moving the start up to
5 ms recovers 1/15 on 1495 and 2/15 on 246. Searching the whole
clip and stretching or shrinking timing by up to 1% recovers 3/15
on each. Reversal gives four on each. Of 999 permutations, 909 and
999 respectively do at least as well as the free fit. Eight of ten
March 2 tag controls recovered at least 80% with the constrained rule.
They cannot establish sensitivity for these other recorders.

**An alternative for 246.** The five-click pattern in DominicaCodas
line 856 (also S28V FULL 2263, 2005) places five peaks within 2 ms
with one common start adjustment. The other five-click pattern,
S19A 2035 on a different part of 31 March 2015, places four.
Both can place five at 5 ms. In the [later rank check](alt-plan.md)
the 2005 pattern has four strong ranks and the 2015 pattern two.
Neither passes that stricter five-out-of-five test. S28V 6255,
a 2012 alternative for 1495, has zero and one strong ranks.
Multiple tables can describe the same observation.

## Can the search recover a known date?

**Initially encouraging.** From 219 verified clips in T-5018's
[order and duration join](../pulse-repair/sources.md), 218 have
labels. Excluding repair flags, fewer than five clicks and gaps
under 30 ms leaves 147. The timing, hit fraction and reversal rules
pass 41/42 nonfocal and 105/105 focal links on 2 March 2015,
against 0/147 displaced by 30 ms. None of the 147 has 15 clicks.
They cannot directly calibrate a fifteen-click attribution.

**A harder search.** After testing 1495, we [fixed a search](https://github.com/weals-theater/whales2human/commit/736e1b11a8b35ef92c70643161027e8ac7100857)
in the other 78 clips of 1423–1501. Of 18,063 S28V FULL rows,
15,995 passed the count and interval screens. There were 100
duration candidates on 51 clips, 96 on 50 after screening.
[None passed](tail.txt) on time, at either displacement or reversed.
This leaves those files unassigned. It cannot rule out other rows,
audio offsets or another catalogue.

**Two counterexamples.** In a [post hoc positive control](positive.md)
we searched FULL without the date on the 147 known clips. Of 211
eligible candidate rows, 127 consistent links and *two incompatible
dates* survived. Both conflicts also had a passing reference. Removing
ambiguous assignments left 125 single matches. A good score, even
against a large pool of donors, need not identify the right recording.

## Does a closer peak select the linked row?

After the two conflicts we [specified a peak comparison](peaks-plan.md)
locally. For every different-date candidate with the same click count
and duration within two frames, compare the median absolute error
between the interior marks and the center of the 13-sample segment
with highest energy in each search window. Use ±4, ±8
and ±12 ms without refitting. At ±8 ms on channel one, the two
reference medians are 5 and 4 samples at 48 kHz, against 137.5
and 155 for the conflicting rows. The reference won all 47
comparisons in 42 clips at all widths and on both channels.
[Counts and errors](peaks.txt). Forty-six rivals had five clicks.
We saw the collisions before choosing this check.

**The strong rule failed on earlier recordings.** We then [fixed the
transfer](https://github.com/weals-theater/whales2human/commit/3ce800aa75e37009672a90f67dec38ad059757a1)
to T-1011's 2005 mono links, excluding 246's entire labelled date.
All 117 eligible WAVs were checked against their digests. At ±8 ms
the reference beat 201/253 different-year rivals. Requiring a win
over every rival at all three widths gave **68/117** against **11/117**
with both templates displaced 30 ms. Equal weighting of the eight
dates gives **59.52% versus 11.08%**. The 48.44 point gain cleared
30 points, but 59.52% missed 90% and every date deletion missed 80%
(range 53.73–68.02%). [All failures and dates](transfer.txt).

These dates range from one to 60 clips. Recording systems, rival
counts, overlap, annotation precision, missing clicks and reflections
vary. The two scores measure agreement with earlier links, not the
accuracy of assigning a whale or the probability of a false match.
The [next test](../../theories/current/duration-traps.md) needs
independent timing records and known long trains on the relevant
devices. No caller, recipient, hearing or behaviour was tested.

## How to reproduce

[Inputs, credit and commands](replay.md). Codex agents independently
read PCM, reconstructed the joins, caught the rank-direction bug and
checked the controls and transfer for @weals-theater. No audio,
catalogue rows or private paths included.
