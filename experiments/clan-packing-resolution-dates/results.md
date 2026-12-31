# Recording days and timing resolution in the Pacific clan comparison

T-5203 ([#5203](https://github.com/DenisSergeevitch/whales2human/pull/5203)), 2026-12-31, @antonakulov with OpenAI Codex. Exploratory audit of [T-4561](../../theories/current/clan-acoustic-packing.md) by @lebedevilya. [Frozen plan](plan.md) in `801a023cc8`, [full numerical output](summary.txt).

**The original EXPANSION result reproduces. It misses the joint robustness test.** With 500 codas per clan, the rank correlation between repertoire size and acoustic spread was +0.7857 (p = 0.0480). Removing the rows measured in coarse steps strengthened it. With those rows removed **and** each clan represented by ten days of 50 codas, the correlation was +0.6786 (p = 0.1095). The direction survived. Seven clans leave considerable uncertainty about the size of the association.

## What changed the answer?

A coda type counts toward repertoire size K once it occurs at least five times in a draw. Spread measures how far type averages lie from their common center in rhythm and log duration, comparing only types with the same number of clicks. Each type in a click-count group with at least two retained types gets one vote in that average. A lone type counts only toward K. The seven observations for the correlation are the seven clans' means over 200 draws. The table gives two-sided exact p values from every permutation of the seven labels.

| Draw of 500 per clan | Available codas | Spread rho | Extreme / 5,040 | p |
| --- | ---: | ---: | ---: | ---: |
| Original, pooled | 22,013 | +0.7857 | 242 | 0.0480 |
| Original 10 ms sensitivity | 21,803 | +0.7143 | 444 | 0.0881 |
| Exclude coarse rows only | 20,425 | +0.8571 | 120 | 0.0238 |
| Restrict to days with at least 50, pooled | 20,105 | +0.7143 | 444 | 0.0881 |
| Match days only, ten by 50 | 20,105 | +0.7500 | 334 | 0.0663 |
| Exclude coarse rows and restrict days, pooled | 18,491 | +0.7857 | 242 | 0.0480 |
| **Exclude coarse rows and match days, ten by 50** | **18,491** | **+0.6786** | **552** | **0.1095** |

The last two rows draw from exactly the same codas. In a pooled draw, busy days contribute more. In the last row, each selected day contributes 10%. For example, 9 April 2000 supplied 1,959 of REG's 8,100 original codas. In the matched draw it supplies either 50 or zero. All 200 draws were usable in each sampled arm. The change in ranks matters. PO had a larger mean repertoire than SI in the restricted pool (17.25 versus 16.265), yet a smaller one after matching (15.86 versus 16.22). PO's spread stayed above SI's. Day selection and finite random draws both affect the comparison.

**Robustness scored FAIL and the joint screen gave NULL_OR_UNDERPOWERED.** The joint test required rho at least +0.75 and p at most 0.05. Both missed. Nearest-neighbor distance also missed the opposite, crowding criterion (rho +0.1786, p = 0.7131). The original decision remains EXPANSION. Spread rho was +0.8571 at 300 codas and +0.8829 with all codas. All seven original clan deletions kept the positive sign. Only the original replay used that full procedure. Its nearest-neighbor correlation was −0.2857 (p = 0.5560).

## What the 10 ms check lets through

The [original scorer](../clan-acoustic-packing/score.py) kept a row for its extra fine-grid analysis when any gap rounded to milliseconds was not divisible by ten. **The primary analysis had no grid filter.** [T-3399](../pacific-steps/README.md#the-days) identifies a 12.5 ms pattern written in 5 ms increments. For example, 55 of the 197 FP rows on 28 March 1993 contain a recorded 165 ms gap, which passes the old check. Literal division by 12.5 would miss it too. We applied T-3399's date and gap rule row by row, retaining finer rows on mixed days. [T-4403](../pacific-clock/README.md) discusses uncertainty in the actual clock. This audit cannot establish the hardware sampling rate.

| Clan | Passed / flagged before cleaning | Passed / flagged after cleaning | Original date labels | Qualifying days after both screens |
| --- | ---: | ---: | ---: | ---: |
| FP | 564/598 | 496/518 | 27 | 17 |
| PALI | 0/0 | 0/0 | 15 | 12 |
| PO | 131/138 | 128/135 | 15 | 12 |
| REG | 0/0 | 0/0 | 50 | 38 |
| RI | 0/0 | 0/0 | 19 | 14 |
| SH | 1,050/1,345 | 698/820 | 54 | 20 |
| SI | 170/195 | 102/115 | 16 | 10 |
| **Total** | **1,915/2,276 (84.14%)** | **1,424/1,588 (89.67%)** | | **123** |

Zero denominators mean no flagged rows. Across 21 coarse dates, 28 March 1993 alone contributed 176 passes among 197 flagged FP codas. The old check also removed 73 unflagged raw rows, 46 after cleaning. The 1,915 figure describes raw filter behavior. Only 1,424 flagged rows actually reached the parent's fine-grid pool.

The [four S02 warnings](../../tools/known-faults.csv) were checked. From 24,237 raw rows the replay dropped 1,408 for metadata, 91 for intervals and 725 exact duplicates in sequence. No additional click-count or year exclusions occurred. Text coda numbers had no role. Near doubles can remain. The PO row marked 3 June 1986 with year 1987 did not survive cleaning. All 36 SH rows dated only 1992 survived, forming one label. Thus the reported 54 versus 15 (3.6-fold) counts labels. SH has 53 complete dates. Date-based draws omitted all uncertain dates. After coarse exclusions, 20,425 rows remained, then 20,389 with secure dates and 18,491 on days meeting the 50-call minimum.

## How much leverage do individual groups have?

- Dropping any one clan from the joint means left a positive rho (+0.6000 to +0.8286). Dropping PO gave the upper end. The middle 95% of the 200 joint draw correlations was +0.4364 to +0.9286. This measures resampling variation with the same seven clans fixed.
- SI had only ten qualifying days. For the deletion diagnostic we therefore used nine days per clan throughout, including its reference (+0.6786, p = 0.1095). Dropping 9 April 2000 left that score unchanged. Dropping 17 April 1987 (PO) gave +0.8571, p = 0.0238. Across 123 omissions the range was +0.6429 to +0.8571 and 11 passed both thresholds. These overlapping reruns are sensitivity checks. They supply no additional votes.
- The 50-call threshold favors productive days. The matched design changes the population of days and how much weight each gets. Excluding coarse rows also changes era and location. Dates can share individuals, and the [clan names themselves depend on repertoires](../../theories/current/clan-name-leak.md). The exact p values assume exchangeable clan ranks. These comparisons cannot identify a cause, demonstrate absence of expansion or establish a listener response.

## Replay and credit

The [S02 ledger](../../SOURCES.md#s02-pacific-codas) credits Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues and the Pacific survey and archive teams (2022). We reused version 2 of their Pacific CSV, the same recordings as T-4561. No independent encounters were reserved. No separate data license was apparent in the ledger. Only derived counts and scores are shared. The parent outcome and preliminary estimates were already known when the plan was fixed. No rules changed after scoring.

From the repository root with CPython 3.11+ and the local S02 CSV under WHALES_DATA_DIR (default ~/whales2human-inputs), run sequentially.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
D=experiments/clan-packing-resolution-dates
nice -n 10 python3 -I -B "$D/analyze.py" | cmp - "$D/summary.txt"
nice -n 10 python3 -I -B "$D/recount.py" | cmp - "$D/summary.txt"
```

Both comparisons should exit zero with no output. Both programs verify the plan and nine inputs, rebuild the parent scores and stop on a discrepancy. [Analysis](analyze.py) uses direct centroid distances and rank products. [Recount](recount.py) uses integer timing checks, indexed draws, pairwise squared distances to recover dispersion and a distribution of squared rank distances. Both were written by the same agent. They check arithmetic on shared data. The next biological test needs comparable recording effort on fresh encounters and clan assignments made independently of these sounds.
