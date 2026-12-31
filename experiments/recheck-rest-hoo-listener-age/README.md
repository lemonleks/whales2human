# T-5309 · Matched-age rest hoo comparison

The [report](../../theories/current/rest-hoo-listener-age.md) gives the result and limits. The [plan](plan.md) was committed before scoring; scorer commit `3813168d686b93068c519cf9690d31cd5a7ed397` was also committed before scoring. The original researchers are [Alice Bouchard and Klaus Zuberbühler](https://doi.org/10.1007/s10071-022-01597-6), with archive versions and terms in the [source ledger](../../SOURCES.md#s5309c-sonso-chimpanzee-rest-hoo-annotations).

From the worktree, put the three pinned Figshare files in `../private` using their exact names in the plan. The scorer uses Python and `openpyxl`. The workbook-XML recount uses only the standard library.

```sh
python -I -B experiments/recheck-rest-hoo-listener-age/check.py --pairs ../private/rest-hoo-pairs.json
python -I -B experiments/recheck-rest-hoo-listener-age/recount.py
```

The [scorer](check.py) verifies the input hashes, builds the risk sets, and reports matched continuation, discordance, date-component resampling, and sensitivity results. It uses a synthetic paired example with an unequal-age artifact, a bout ending exactly at comparison time, and a later call that leaves a comparison eligible. The [recount](recount.py) reads the archived cells through the XLSX XML for the selected pairs, checks the exact cue key, clock and matching conditions, and independently computes the observed outcomes and date components. It verifies the supplied pairs and their outcomes. Candidate enumeration and deterministic match order remain in the original scorer.

Of 1,513 bout rows, 1,454 survived the bout-level checks. Of 93 remaining other-caller marks, 43 qualified as cues. Four did not have an eligible landmark. Five had a preceding or conflicting RH-bouts mark. Another 41 failed the initial-caller or exact unique raw-call confirmation rule. Twelve of the 43 validated cues had any same-age comparison matching the context rules, and all twelve were matched. The full scorer and recount output is in [output.txt](output.txt). The generated JSON goes to the private input directory and retains every eligible cue, candidate count, selected pair, recorded time, each outcome and unit weight.
