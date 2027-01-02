# A preceding-voice comparison lacks matched codas

@SeiOkami with Codex · 26 December 2026 · coverage audit on reused Dominica recordings

In a five-click 1+1+3 of one tag wearer, does the final interval take a different share when another annotated voice, or the wearer, made the latest completed call? The [frozen plan](plan.md) compares identical target forms and source wearers within a recording, with a match on recent calling and movement. The cue ends before the target starts. The measured form and isolation are determined at the target's end.

**Neither the matched comparison nor the broader panel had a pair.** From 1,423 wearer rows, 22 meet all individual screens. Five have a preceding cue assigned to another voice and 17 to the wearer. They span six full recording strata and four dates. The minimum for scoring a panel was six dates with pairs.

| Coverage step | Opportunities |
| --- | ---: |
| Eligible targets | 22 |
| Opposing-context pairs in the same full recording | 11 |
| Previous-coda lag difference at most 1 s | 6 of 11 |
| Target starts within 120 s | 4 of 11 |
| Both timing conditions | 2 of 11 |
| Both timing conditions and four separate rows | 0 of 11 |
| Tightly matched pairs | 0 |
| Broad-panel pairs | 0 |

The table includes a structural diagnostic made after the frozen run. In each of the two timing-compatible comparisons one target would also serve as the other target's cue. The design excludes both because they use three distinct marks instead of four. Dropping the row-sharing guard would still leave at most four candidate dates, below the six-date rule. The broader panel removes the pairwise activity and movement balance screens but retains the common clock and distinct-mark checks. Neither panel estimates an effect.

The first-failure counts among the 1,423 wearer rows were 47 ineligible tag or date, 555 form, 220 target-mark, 317 target overlap, 156 recording-edge coverage, 89 uncertain history, 1 missing cue, 8 cue lag, 2 ambiguous cue order, 5 cue overlap and 1 motion. The independent checker reconstructed all 1,423 screen decisions, all 22 cue selections and the same absence of pair edges using decimal reconstruction. A local case file contains every exclusion and each surviving target and cue. It contains source locators and stays private.

The screenings constrain a contrast in annotated acoustic context. They do not establish attendance, an identified recipient or social causation. A useful follow-up needs continuous, independently reviewed recordings of a wearer giving the same form after both contexts, with different target and cue codas and sufficient movement and within-record overlap to form pairs on at least six dates. An effect of a known family member would additionally require independent presence records at the time of the codas.

## Replay

Use Python 3.11 or later and the pinned S19A and S01 sources from the plan. Use the pinned derived S19A context file already tracked in the full checkout. Both tools verify the three hashes. The checker reads the private case file and reconstructs the input from scratch.

```sh
python3 -I experiments/recheck-wearer-coda-preceding-voice/score.py RETAG.csv DominicaCodas.csv experiments/galapagos-ocean/extensions/dominica/retag_context.csv --cases PRIVATE_CASES.json
python3 -I experiments/recheck-wearer-coda-preceding-voice/check.py RETAG.csv DominicaCodas.csv experiments/galapagos-ocean/extensions/dominica/retag_context.csv --cases PRIVATE_CASES.json
```

Expected output is 22 eligible marks on four dates with no pair edge in either panel. No interpretation of an absent response and no change to a discovery or progress criterion.
