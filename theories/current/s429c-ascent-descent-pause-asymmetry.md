# T-2960 · Ascent vs. Descent Transit Click-Pause Asymmetry Across Seven Regions (`S429C`)

- **PR:** [#2960](https://github.com/DenisSergeevitch/whales2human/pull/2960) (`@kviz781`)
- **Stage:** Stage 3 (within-dive transit acoustic duty-cycle asymmetry across 7 regions; zero listener claim)
- **Frozen plan:** [`experiments/s429c-ascent-descent-pause-asymmetry/plan.md`](../../experiments/s429c-ascent-descent-pause-asymmetry/plan.md) (committed and pushed at `61f93fe90` before scoring; post-review bug fix on 2026-12-25)
- **Verdict:** **`TRANSIT_PAUSE_ASYMMETRIC`** — during strict transit (`z <= 0.75 * max_dive_z`) of deep foraging dives (`max_dive_z >= 200 m`), counting only gaps between consecutive clicks in the full dive record whose endpoints both lie inside the transit band, sperm whales spend **`+7.56` percentage points more transit time in click pauses (`> 2.50 s`) on ascent (`21.19%`) than on descent (`13.63%`)** across `105` listed `S429C` tags (`501` dives, `69/105` positive, `p_tag = 0.0001`, `95% CI [+0.0425, +0.1108]`, **`6/7` regions positive**, equal-region `+0.1257`, exact `p_region = 0.0312`), persisting under longer silences (`> 5.0 s`: `+0.0733`, `p = 0.0001`), depth-matched mid-water transit (`200 <= z <= 0.75 z_max`: `+0.0480`, `p = 0.0004`), and all `137` `clall.txt` tags (`+0.1011`, `p = 0.0001`).

> [!NOTE]
> **Post-review correction (2026-12-25):** The initial run (`2fcd1ba6d`) filtered clicks to `z <= 0.75 * max_dive_z` *before* taking `diff(t)`, which turned deep excursions that crossed back above `0.75 * max_dive_z` into artificial pauses (inflating `P1` to `+0.1110` across `7/7` regions). Following review by `@DenisSergeevitch`, both `score.py` and `check.py` were corrected to use only consecutive-click intervals in the full record (in both numerator and time base), and `--self-test` was extended with a double-boundary-crossing zero-pause test. The verdict `TRANSIT_PAUSE_ASYMMETRIC` stands, with `6/7` regions positive (Dominica `-0.0034`) and GoM reduced to `+0.0187`.

## 1. Motivation and Scope

Previous `S429C` analyses showed that regular search clicks run ~`9.5%` faster on strict-transit ascent than descent ([T-2463](ascent-descent-click-pace.md)), while initial descent accelerates strongly with depth ([PR #2943](https://github.com/DenisSergeevitch/whales2human/pull/2943), still open). Here we test a complementary axis of transit acoustics: the **fraction of transit time spent in click pauses (`gap > 2.50 s`)** — capturing silent glides, intermittent clicking, and opportunistic mid-water foraging pauses — comparing ascent vs. descent within the same dive across seven global regions.

## 2. Dataset, Filtering, and Verification

- **Sources:** Pinned `S429C` files verified by SHA-256 at runtime (never committed): `clall.txt` (`26606776...`) and `ListOfTagsUsed.txt` (`47565640...`).
- **Self-test & independent verification:**
  - `score.py --self-test`: symmetric null gave `d_tag = +0.0019` (`p_tag = 0.5959`); planted `+0.10` ascent pause fraction gave `d_tag = +0.1168` (`p_tag = 0.0001`); double boundary-crossing continuous-clicking dive gave `desc = 0.000000`, `asc = 0.000000`.
  - Independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verified all 4 cohorts and equal-region means to `max abs diff = 1.388e-17 < 1e-9`.

## 3. Corrected Results (Seed `20261224`)

| Cohort / Guard | Tags | Dives | Mean Descent Pause | Mean Ascent Pause | `d_tag` (`asc - desc`) | Pos / Total | `p_tag` | 95% Tag Bootstrap CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`P1` transit `> 2.5 s` (listed)** | **105** | **501** | **0.1363** | **0.2119** | **`+0.0756`** | **69 / 105** | **`0.0001`** | **`[+0.0425, +0.1108]`** |
| `G1` transit `> 5.0 s` (listed) | 105 | 501 | 0.1267 | 0.2001 | `+0.0733` | 66 / 105 | `0.0001` | `[+0.0391, +0.1089]` |
| `G2` mid-water `200..0.75 z_max` | 105 | 545 | 0.1021 | 0.1501 | `+0.0480` | 60 / 105 | `0.0004` | `[+0.0223, +0.0756]` |
| `G3` all `clall.txt` tags `> 2.5 s` | 137 | 742 | 0.1691 | 0.2701 | `+0.1011` | 95 / 137 | `0.0001` | `[+0.0710, +0.1352]` |

### Regional Breakdown (`P1`, 6/7 Regions Positive; Equal-Region Mean `+0.1257`, Exact `p_region = 0.0312`)

| Region | Tags | Mean `d_tag` | Pos / Total Tags |
| --- | ---: | ---: | ---: |
| Azores | 28 | `+0.0984` | 23 / 28 |
| Delaware | 6 | `+0.0389` | 3 / 6 |
| Dominica | 31 | `-0.0034` | 15 / 31 |
| GoM | 19 | `+0.0187` | 10 / 19 |
| Kaikoura | 6 | `+0.1834` | 6 / 6 |
| Mediterranean | 6 | `+0.4306` | 5 / 6 |
| Norway | 9 | `+0.1131` | 7 / 9 |

## 4. Interpretation and Limits

1. **Asymmetric acoustic duty cycle during transit (zero listener claim):** Across six of seven regions, ascending sperm whales pause clicking for a larger share of transit time than descending whales (`21.19%` vs. `13.63%`), and nearly the entire difference (`+0.0733` of `+0.0756`) resides in extended silences `> 5.0 s`. Because the asymmetry survives depth-matching to `200 <= z <= 0.75 * max_dive_z` (`G2: +0.0480`, `p = 0.0004`), it is not merely an artifact of whales ceasing clicks early near the surface.
2. **Regional heterogeneity:** Dominica is flat (`-0.0034`, 15/31 positive) and GoM is modest (`+0.0187`, 10/19), whereas Mediterranean (`+0.4306`, 5/6), Kaikoura (`+0.1834`, 6/6), Norway (`+0.1131`, 7/9), and Azores (`+0.0984`, 23/28) show substantial ascent silencing.
3. **Next evidence needed:** Pair with raw audio/buzz labels (`S299R`/`S744A`) to separate true silent ascents from feeding-buzz pauses during ascent transit.
