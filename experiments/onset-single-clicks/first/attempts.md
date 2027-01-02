# Attempts

The thresholds in `plan.md` were not changed. No reflection, fitted axis, or half-second deletion was added.

## 1 January 2027, before any score

The first launch died while opening a process pool: this machine refuses the semaphore that `multiprocessing` uses (`PermissionError` on `SemLock`). No deployment was read. Workers now run as separate interpreters when that happens, still at most eight, and the same functions as the pool. A second launch died while reading recording names: the release stores them as a dictionary split into chunks, and `dictionary_decode` is not a method of a chunked column. Names are cast to strings and then combined. Neither change touches a screen, a window, or a threshold.

## 1 January 2027, the check in `check.txt`

`check` finished. `pipeline pass=no`. Two requirements failed, and one passed.

**The score function is the published one.** Fed the published listener strings and the published beginnings, with no release click, it returns −0.6622 points and F p = 0.20295 on `2022` with `2024` (1,047 cases, 449 beginnings, 54 weeks) and −0.8463 points and F p = 0.18265 on `2023` (559 cases, 210 beginnings, 25 weeks). The published line is −0.66 points, p = 0.2029, and −0.85 points, p = 0.1827. The function is not the cause of the miss below.

**Case recovery failed, and the plan says not to repair it by a reflection.** Rebuilt rows and published rows in the same recording match in time: the median absolute difference of a greedy pair is 0.003 s, and 377 of 378, 269 of 269 and 242 of 242 pairs are under 0.2 s. On `2022` the bearing differences lie in one open semicircle (378 pairs, largest gap 351.5°, median −23.35°). The offset is kept and 467 of 591 published cases are recovered. On `2023` (269 pairs) and `2024` (242 pairs) the largest gap between those differences is 17.7° and 19.5°. The differences do not lie in an open semicircle, so those deployments get no offset and no recovered case. The sums of the paired bearings do lie together, which is what a reflection looks like. `plan.md` says that when the gap is under 180° the deployment fails and no reflection is tried, and the plan does not add a reflection in order to pass. That rule was left as written. The pools are 467 of 1,047 (floor 943) and 0 of 559 (floor 476).

**The point bands passed and the p bands did not.** On every rebuilt case, not only the recovered ones, H2 is −0.7720 points on `2022` with `2024` (band −1.16 to −0.16; 1,099 cases, 480 beginnings, 53 weeks) and −1.1384 points on `2023` (band −1.35 to −0.35; 550 cases, 204 beginnings, 26 weeks). F p is 0.08795 and 0.10600. The bands are 0.1529 to 0.2529 and 0.1327 to 0.2327. Bearings are not an input of H2, so a reflection would not move these two p values. They are the rebuilt steps, which are not the published strings. The bands were not widened.

Recording screens remove one published case on `2022` and one on `2023` (the `fit` screen). Length mismatches are zero. That loss is too small to explain either failure.

The count that follows is from this unchecked pipeline. Rule 1 gives no reading on either set.
