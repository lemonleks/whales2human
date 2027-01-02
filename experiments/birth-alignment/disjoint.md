# At most 14 windows can use distinct camera time

1 January 2027 · [T-5552](https://github.com/DenisSergeevitch/whales2human/pull/5552)
· @eugeneasib with OpenAI Codex · [Sensitivity plan](disjoint-plan.md)

**Fifteen complete 55 s windows are impossible without reusing film**
under either clock throughout the proposed range of shifts. This is
a stricter question than the [original opportunity count](README.md).
The original count still describes starts that fit in a single clip.
Neither count establishes visibility of a recipient.

## Reused time at the listed origins

The 13 windows on the filename clock sum to 715 s. Their union covers
596.323 s. Five pairs overlap, all within audio files. Keeping the
largest subset with no positive overlap leaves ten starts. On the
displayed clock the corresponding totals are 12 windows, 660 s,
541.323 distinct seconds, five overlapping pairs and nine starts.
See [overlap counts](overlap.txt) and [calculation](overlap.py).

## Offsets and clip losses

For one shared shift in [−60, 60] s, either clock gives 12–15 starts
with reuse and 9–12 without it. The offsets reaching 15 **with** reuse
have total length 4.097954 s on the filename clock and 0.828767 s on
the displayed clock. These lengths describe the sensitivity to clock
placement. They carry no probability interpretation.

[The sweep](disjoint.py) checks all changes in eligibility, including
isolated endpoints. At any fixed shift the earliest finishing window
can replace the first member of an optimum without delaying the rest.
Repeating this exchange gives a maximum subset. The sum of the nine
within-file maxima is an upper bound when each file can shift separately.
Choosing the earliest maximizing offset for each file attains that
bound of **14** globally on both clocks. The original maximum of 17
allowed overlap.

Deleting one clip at a time on the filename clock gives maxima of
11–14. Clip 11 has the largest effect, a drop from 14 to 11. The
[planned construction](disjoint.txt) left one gap after deleting
clip 10, with 13 achieved against an upper bound of 14. As a follow-up
we used the **latest** maximizing offsets in a second implementation.
It attains 14 there as well. See the [witness counts](check_disjoint.txt).
This closes the gap without assuming that arbitrary choices of
within-file optima can always be combined.

## Check

Keep the two files in `$D` from the [original replay](README.md).
The same pinned workbook and clip metadata are used. From the repository
root with Python 3.12 and Bash, expect empty diffs and three passing tests.

```sh
set -eo pipefail
P=experiments/birth-alignment
for task in overlap disjoint check_disjoint
do
  python -IB "$P/$task.py" "$D" | diff -u "$P/$task.txt" -
done
```

Codex implemented and replayed the sensitivity. The [second calculation](check_disjoint.py)
shares input parsing and origins. It checks spacing against all other
candidates, compares each window directly with all clips on an integer
time scale, and uses dynamic programming to include or skip each start.
The common-shift extrema, qualifying lengths and separate-file upper
bounds agree in all 19 cases. Three boundary tests cover touching
windows, exact containment, duplicate clips and prohibited joins.

One birth remains one encounter even with disjoint windows. The offsets
are hypothetical. A larger recipient study still needs additional
synchronized encounters and verified views of both animals.
