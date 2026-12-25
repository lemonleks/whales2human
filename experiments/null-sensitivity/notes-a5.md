# Notes · a5 delayed-motion (24 December 2026, before full scoring)

- **G5 fails as planned.** Training tag 106a has its usable cues 84 to 174 s after the time the tag went on the whale (9,925 s). The program needs 120 s of history. If the record moves later by 60 s or more, 106a keeps no case and the program stops with an IndexError in its leave-one-date-out block, before any test score. That is every world with a positive sign for 16 April 2014: 56% of 200 zero-dose worlds. Support 44%.
- The plan's one remedy (60 to 120 s) gives the same 44%, because the sign decides.
- Such worlds are returned with stat NaN, support 0, survive 0, passed 0 and a note. They are not errors.
- **Proposed amendment, off by default:** `W2H_A5_106=earlier` always moves 16 April 2014 to earlier times by the drawn size. Its link is broken as before, 5 training cases remain (10 in the real run), support is 100% in 200 zero-dose worlds. It needs a decision before scoring. Without it a5 is "not assessable" under section 7.
- **Few scored cues are answered.** One response per bout answers 116 of 524 scored triples at q = 1 (G3 run). `answered=` in the note counts them per world.
- Statistic: central date-mean gain (published −0.020770). Survive: ≥3 dates with ≥10 triples, ≥15 mixed triples, gain above zero and above both displaced gains. Passed: also ≥.001, positive on ≥3 dates, positive margin on every date deletion, tail ≤ .05. The plan of the test has a further bullet of challenges (own codas, pre-spike screen) that bars a recipient *interpretation*; it is not in the quoted rule and is not part of passed. All numbers are read as printed, to six decimals.
- Cue: S01 rows with Whale other than 1, for 103a S19A rows with Focal other than 1. All 13 tags the program reads are planted, training dates included.
- Burst: 10 samples from floor(10 × (last click + U(4, 5.5))), signs alternating, raised-cosine envelope over the full second, one random direction in three dimensions, scaled so that its largest sample-to-sample change is m × the tag's own 95th percentile (on-animal, unplanted). It is added to the record, so the resulting change also holds the whale's own movement.
- A burst also raises the 120 s threshold of later cues. This is the program's own behaviour and is kept.
- Missing samples: the program's `covered` test drops the cue under `history` or `followup`.
- S: spike rate at 4 to 6 s over scored triples, mean of the zero-dose worlds that ran. S-a5.json is the plan as written, S-a5-60-120.json its remedy, S-a5-earlier.json the proposed amendment.
- Dominant date for the drop cell: 2 March 2015 (364 of 524).
