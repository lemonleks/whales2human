# Can choosing among the five readers recover 360 pairs?

1 January 2027 · [T-5373](https://github.com/DenisSergeevitch/whales2human/pull/5373) · @eugeneasib with OpenAI Codex

**Even with the true answers, choosing one complete reader output per pair falls short in all ten distorted conditions.** In the most favorable one, weak W2, the five readers together cover exactly 342 of 400 pairs. The [engineering requirement](plan.md) is at least 360 in each of twelve conditions. Only the two undistorted conditions clear this particular hurdle. H400 already scores 387 and 385 there.

This is a post hoc calculation on the [existing synthetic test](../../theories/current/joint-edges.md). The single-reader counts and primary comparison were known. The original J2 versus H400 test, including the false completion constraints and its negative outcome, stands unchanged. The related [T-5263](https://github.com/DenisSergeevitch/whales2human/pull/5263) considered different readers on an earlier panel.

## What even perfect selection can do

In one condition count all 400 backgrounds before refusals. A reader must get both directions right, including the labels and all six interval signs in each direction. Mixing two readers across directions is outside this calculation. A pair is available if any one of H400, J1, J2, J3 and L succeeds. An actual selector would have to choose without seeing the truth.

Let h be the number of H400 successes. Each reader's gain over H400 counts its successes outside that set. The size of the union is at least h plus the largest gain and at most h plus the sum of gains, capped at 400. H400 already covers losses. **The upper bound alone rules out 360 in ten conditions.** With h = 307 in weak W2 and gains of 0, 15, 0 and 34, these four contrasts give 341 to 356 complete pairs. At least four pairs are missing even before using the fifth contrast.

The direct J2 versus L contrast sharpens the bounds. Their total intersection equals the number of J2 successes minus the J2 gains over L. Enumerate the possible counts of common successes outside H400. The rest must fit inside H400. In both regions require all four counts (both, only J2, only L, neither) to be nonnegative. Replace J2 and L by their union outside H400 and bound its union with the J1 and J3 gains as above. Keep the smallest lower and largest upper bound across feasible counts.

For weak W2, H400 gets 307 and L retains them all plus 34. J1 and J3 add no successes outside H400. J2 gains 15 over H400, but just one over L. This gives 341 + 1 = **342**. All five fail on the other 58, leaving a deficit of 18 even if every available pair could be selected.

## How much room is left?

After using the J2 versus L counts, the ranges for W2 and P5 respectively are

- Solo — 389–390 and 388–389.
- Weak ends — 342 and 340–341.
- Bursts — 292–300 and 286–292.
- Both — 224–230 and 219–221.
- Drift — 335 and 333.
- Mixed — 205–209 and 206–208.

These are logical bounds from the reported totals. Where a range remains, the actual group overlap is unknown. The same backgrounds recur across conditions. The ranges do not quantify uncertainty on fresh signals. Even the upper bound beats L by at most eight pairs in any condition. A useful next test would ask if a new reader can recover failures shared by all five on fresh backgrounds while keeping the original false completion limits.

## Reproduce from the repository root

Use Python 3.10 or later and the standard library. The [calculation](pair_ceiling.py) reads only the [primary counts](primary.txt), key 26371301, [pinned revision](https://github.com/eugeneasib/whales2human/blob/cb6e65c002224da5b939c989c84a01bb4e96281d/experiments/joint-edges/primary.txt). It checks SHA-256 after normalizing CRLF to LF, all 60 joint tables and all 60 gain/loss comparisons. It prints both sets of bounds and minimum deficits. For the [complete table](ceiling.csv), use `--csv` to send only the CSV to standard output. Each row gives the five CC counts, reader gains and losses, the lower and upper bounds, and the same bounds after adding the J2 versus L contrast. The deficit is max(0, 360 minus the upper bound). An impossibility flag of 1 requires a strict upper bound below 360. A flag of 0 alone cannot prove that a selector would achieve 360.

```sh
python3 -I -B experiments/joint-edges/pair_ceiling.py
python3 -I -B experiments/joint-edges/pair_ceiling.py --csv
python3 -I -B experiments/joint-edges/test_pair_ceiling.py
```

The [eight tests](test_pair_ceiling.py) include all 32,768 assignments of five success sets on three groups and a separate enumeration of the eight membership regions of H400, J2 and L on the reported counts. They compare the generated CSV byte for byte with the checked-in table after normalizing checkout line endings. Expect ten failures of the 360-pair requirement and a maximum gain over L of eight. OpenAI Codex prepared and ran the analysis and arithmetic checks. Reuse of [S4955M](../../SOURCES.md#s4955m), @eugeneasib (2026), under the repository MIT terms, is limited to the published synthetic summary. No new recordings or biological inferences.
