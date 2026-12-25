# Notes · a3 turn-window (24 December 2026, before full scoring)

- **Plan error, link not fully broken.** The plan displaces only the second tag of a pair. In 37 of the 101 scored cases the listener is the first tag (090a 14, 091a 19, 119a 4), so its own movement stays at the true alignment with the cue. Cells follow the plan. `both_zero` and `both_q1_f0.5` move both tags by the one displacement of the date; they are extra and in no headline list.
- **Few scored cues are answered.** One response per bout, keyed to its first cue, answers 14 of 101 scored cases at q = 1 in the planted worlds inspected and in the G3 run. `answered=` in the note column counts them per world. "Every whale that hears the cue responds" therefore means about one scored coda in seven. Not changed.
- Statistic: the role contrast B minus A, equal dates (published −.092077). B gain, A gain, the April contrast and both numbers without 2014-04-29 are in the note.
- Survive: ≥20 pairs, ≥3 dates, ≥5 cases on 1 April, and B gain and contrast positive on average and on 1 April.
- Passed: also both positive for every date omission, both centred comparisons positive, and B gain and contrast positive on average in the challenges the plan of the test names and the program prints: 0.1 s steps, 1 s steps, body axis, links within .1 s, 12 s spacing, positive pitch. `net` and `reply` are printed but set no condition. The role-swap sign test has no threshold (its smallest tail with four dates is 1/16), so it is not used.
- Cue: S19A rows on the listener's tag with Focal other than 1.0. All eight tags are planted, because each is a listener for some calls.
- Planting: start = onset + U(0, 2) s; for 40 samples each of head, pitch, roll moves toward its start value by the fraction f; the offset at 4 s returns to zero as a raised cosine over 30 s. Head and roll are unwrapped first, pitch is clipped at ±90°. Overlapping responses act in time order on the already changed record. Depth is untouched. 119b: pitch and roll only (wrong heading axis).
- Displacement stays inside the on-animal span, cut also at the program's release limit. All other samples of a displaced tag are missing. An undisplaced tag keeps its whole record.
- Missing samples: the program demands finite angles and depth from −4 to +4 s at each origin and drops the pair under `coverage`.
- S: median absolute deviation of log(1 + observed rate) of the listener at onset, per world, mean of 200 zero-dose worlds.
- G3 has no 8 × S here (size is a fraction). f = .9 was used at real alignment.
- Dominant date for the drop cell: 2015-03-31 (48 of 101).
- Speed: in short runs scipy's rotation is computed only from 130.5 s before to 10.6 s after any coda on the tag; every other sample is NaN. The program reads nothing outside. Full runs use scipy untouched; 40 of 40 worlds agree.
