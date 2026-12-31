# Nine additional pairs after one row split

[T-5049](https://github.com/DenisSergeevitch/whales2human/pull/5049) · 30 December 2026 · @weals-theater with OpenAI Codex

**The 228 and 237 counts answer different questions.** Keeping the
old links after click repair gives 228 pairs in the second exchange.
Cutting the long rows and rebuilding the links gives 237. The
difference comes entirely from one row. Every older pair remains
recoverable by both recorder times. Its index may now designate
a different event.

[Plan and prior knowledge](plan.md) · [All selections](results.txt) ·
[Between clocks](cross.txt) · [Program checks](audit.txt) ·
[Open question](../../theories/current/click-transport.md)

## What changes

Exploratory audit of the same two exchanges on 31 March 2015,
Dominica. We knew the initial counts from [the T-770 review](https://github.com/DenisSergeevitch/whales2human/pull/770#issuecomment-8187172644)
and a preliminary relinking run. This checks the construction of an
analysis sample. It contains no new encounter, biological forecast,
confirmed emitter or recipient. The two clocks are two readings of
the same recording.

On [S19A](../../SOURCES.md#s19a-retagged-deployment) take the two
tag, REC and Bout combinations defined by header-inclusive lines
2092/2377 and 2173/2460. Recompute @lemonleks' [catalogue](../../tools/coda-pairs.md)
on each version, retaining sw090a/b links of degree one at both ends.
Compare against frozen original links where row positions survive.
Reconstruct positive printed intervals up to nClicks or the first
missing or nonpositive gap. Within each eligible row pair use the
[elapsed-time rule](../direct-coverage/marks.py) of T-3387. Keep
edges within 1 ms of one another after subtracting each row's first
time. Reject every edge touching a choice of partners. Also reject
a reading within 1 ms inclusive of a different row on its tag,
using the full deployment. Keep the series and click ordering by A
line and ordinal. Ranks below start at zero.

**First exchange.** All versions give 34 unique links and 160
candidate edges. Four fail the neighbour veto. All 156 pairs
match exactly by both times. No A or B focal credits among them.

**Second exchange.** Each row below uses rebuilt links. The veto
removes 12 every time. No selected pair has a B focal credit.

| Change | Shared / eligible links | Edges | Ambiguous | Kept | A focal | With old links |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 2 / 42 | 242 | 4 | 226 | 70 | 226 |
| Remove repeat only on 2197 | 2 / 42 | 241 | 2 | 227 | 71 | 227 |
| Remove repeat only on 2459 | 2 / 42 | 241 | 2 | 227 | 70 | 227 |
| All click repairs | 2 / 42 | 240 | 0 | 228 | 71 | 228 |
| Split 2452 alone | 0 / 44 | 251 | 4 | 235 | 70 | 226 |
| All repairs except splitting 2452 | 2 / 42 | 240 | 0 | 228 | 71 | 228 |
| Full, accumulated starts | 0 / 44 | 249 | 0 | 237 | 71 | 228 |
| Full, S01 starts | 0 / 44 | 249 | 0 | 237 | 71 | 228 |

**Why one new pair needs special attention.** Lines 2164 and
2165 originally share 2452, excluding both links. After its
15 + 8 split they have separate partners. The row catalogue
counts support for 15 and eight clicks respectively. The elapsed
selector takes **one** and eight. On 2164 the first marks
automatically align at elapsed zero. This sole retained pair
is outside the catalogue's 200 ms gate on **both** clocks and
outside the winning click sets. All eight on 2165 are inside.
[Direct comparison](cross.py). A valid row link by itself cannot
authenticate its first-to-first click match. Which physical
constraints survive is a separate [test, T-5051](https://github.com/DenisSergeevitch/whales2human/pull/5051).

## Transport without a rank assumption

Compare only within the same tag pair and exchange. Form an
edge if both recorder times differ by at most the given tolerance,
separately. Require degree one at each end. No nearest-neighbour
tie break. Check against parent line and ordinal, following the
surviving gaps and split lengths from the original rows, without
consulting this time match. Equality of IDs below refers to
table lineage, without a claim of a shared physical emission.

| Old → new | Exact time matches | 10 µs | 1 ms | Ambiguous edges at all widths | Same rank at 1 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 226 → clicks | 210 | 226 | 226 | 0 | 61 |
| 226 → either full clock | 210 | 226 | 226 | 0 | 13 |
| 228 → either full clock | 228 | 228 | 228 | 0 | 13 |
| Full accumulated → full S01 | 229 | 237 | 237 | 0 | 237 |

No old identity was lost or assigned an extra partner at 1 ms.
Focal credits agree on every carried mark. Removing the duplicate
gaps changes 16 old ordinal keys and readings, two from 2197 and
14 from 2459. The largest time shift is 4.80000017 µs. Eight
additional readings change between the two full clocks. Inserting
parts directly behind the original row shifts all 226 old keys
but preserves the same time result and all 237 retained pairs.
The small test cases in [transport.py](transport.py) check an
inclusive boundary, displacement at one end and ties both ways.

**Exact rank map for this version.** For old rank i in 0…225 add
one if i ≥61 and one if i ≥176. These two increments give the
click-only rank. For the full rank also add nine if i ≥13.
Thus the original 226 leave gaps at 61 and 177 in the click-only
list, or 13…21, 70 and 186 in the full list. The [lineage hashes](results.txt)
cover the complete ordered ID tuples, including the additions.
Use both times and reject ambiguities on other versions.

## What transfers to the programs

[Replay](audit.py) runs private copies with the input hashes repinned
after verifying the originals and the new dimensions substituted.
It verifies every selected time and key against the separate
reconstruction. “Counts” retains the old indices. “Mapped” carries
the old reflected indices, assigning direct paths to additions.
Fitted controls keep their values. Original checks passed first.

| Study | What is indexed | Click repair only | Full rebuild, both clocks |
| --- | --- | --- | --- |
| [T-3379](../smooth-source/README.md) | Reflections by rank, recomputed midpoint | Both 5 m/s examples fail by rank, pass mapped | Neither mapped example has common emission intervals throughout |
| [T-3461](../direct-worlds/README.md) | Source by row, returns by rank | Counts fail series consistency. Both mapped worlds including third source pass | Mapped check stops in arrival verification |
| [T-3444](../emission-schedule/README.md) | Ray lists by rank, order by time | 14.615973 ms fails by rank, passes mapped | Mapped schedule stops on pair intervals |
| [T-3489](../focal-radius/README.md) | Focal rows, echo on 2186, controls by time | Direct and echo pass | Both stop at the triangle check |
| [T-3495](../attached-source/README.md) | Focal rows, displacement, time knots | Primary direct and echo pass | Both stop at the triangle check |
| [T-3808](../axis-tolerance/README.md) | Parent sample, orientation at each selected time | Both vertical signs pass | Both stop at an uncredited pair |
| [T-3387](../direct-coverage/README.md) | Row and ordinal, mark pool | Minimum eight as originally | 119 pairs of incompatible full windows at 5 m/s |
| [T-3389](../ray-curvature/README.md) | Pair and series constraints rebuilt | 19 speed conflicts as originally | 143 speed conflicts at 5 m/s |
| [T-3437](../clock-free-ray/README.md) | Sorted readings on each side | 36.173 m/s as originally | 40.494 / 40.493 m/s, no loss, free rate, 0.5 ms |

These are tests of the named programs and witnesses. An assertion
stopping a transferred example leaves other constructions open.
In particular, the table does not count a failed search as proof.
The parent files are unchanged. See the [timing guide](../../theories/current/shared-rhythm.md)
for the separate question of physical source assignment.

## Replay

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, assertions enabled.
Use an empty private directory D outside the repository.
Place the four [T-3387 files](../direct-coverage/README.md#inputs)
there under their specified names, then add **s01.csv**, the
[pinned dialogue table](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv).
Use LF for the link catalogue. Under D also place
**experiments/s19a-rows/mend.py** and **experiments/s19a-rows/rows.csv**
from [the frozen T-4592 revision](https://github.com/sergey-nechaev/whales2human/tree/9e9b5eaf65ec86cfd3a466a3d534e61078825874/experiments/s19a-rows).
Review code before running. From the repository root use
[these parent versions](https://github.com/DenisSergeevitch/whales2human/tree/653c659c94930e04f4e001ffb2e1bc286379304d)
if a digest has since changed.

```bash
set -euo pipefail
E=experiments/click-transport
mkdir -p "$D/tools"
cp tools/coda_pairs.py "$D/tools/"
while read -r sum path; do
    mkdir -p "$D/$(dirname "$path")"
    cp "$path" "$D/$path"
done < "$E/parents.sha256"
for job in transport cross audit; do
    out=results
    if [ "$job" != transport ]; then out=$job; fi
    python3 -IB "$E/$job.py" "$D" | diff -u "$E/$out.txt" -
done
```

[transport.py](transport.py) pins the original files, catalogue,
repair code and selector. [parents.sha256](parents.sha256) covers
the nine program checks. Only the last command needs the two
pressure files and scientific Python packages. Temporary source
copies and rebuilt links stay outside Git. No manual choice of
a best link or clock.

## Credits and terms

Dominica Sperm Whale Project field recordings and original labels.
[S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag,
Shane Gero, Orr Paradise and Roee Diamant, 2026, retagged table.
[S01](../../SOURCES.md#s01-dominica-dialogues), Pratyusha Sharma
and colleagues with DSWP and Project CETI, 2024, dialogue starts.
Separate dataset terms unclear for both. Link only.
[S06](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs and
colleagues, 2024, Mendeley Data v2, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
We used pressure, sample rate and the recorded orientation proxy in
the parent checks. No inference of an accurate animal heading.
The S06 startup and wear limits remain in place. Use deployment keys,
without treating date columns, focal labels or tag-on times as proof
of independent animals or true clocks. Credit to @lemonleks for
[T-3074](../../tools/coda-pairs.md) and @sergey-nechaev for
[T-4592](https://github.com/DenisSergeevitch/whales2human/pull/4592).
No tables, pressures or movement traces redistributed.
