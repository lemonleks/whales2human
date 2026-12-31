# Notes before the score

## 29 December 2026, after the plan commit and before any sound was opened

The published beginning list was rebuilt from `HAT2018-501.parquet`. Both lists have 214 beginnings, and every recording, start time and field agrees. Scoring uses the published list, as the plan says.

The archive listing of `HAT2018-501` matches the digest in the plan: 4,671 files.

## 29 December 2026, planted check read before any share

Hosts: 150. Planted at 5.8 dB: 116 of 150 found (77.3%). The 80% line needs 120, so it does not hold. Nothing planted: 22 of 150 (14.7%). The 10% line allows 15, so it does not hold. The 80% and 10% lines were not changed. No share of the beginnings was read before this note. `JAX2020-495`, `SAV2018-509` and `SAV2019-679` were not rescored.

## 30 December 2026, input check revised after review

After the score, `main` brought in an edited paragraph of `tools/whale-minutes.md` from [#4680](https://github.com/DenisSergeevitch/whales2human/pull/4680). The guide's SHA-256 went from `3da8ade87de5003a656405213a8b416393a40a4e71a5b44dde82fb4a8b26f042` to `e83f247279b3621d31dae5b174df45f9a2dfdf04f65ba5d347c927125f987901`, so `run.py check` stopped. The [maintainer review](https://github.com/DenisSergeevitch/whales2human/pull/4988#pullrequestreview-6555381632) pointed this out. The edited paragraph is about other pages that use the tables. The section on directions cited in the plan is unchanged.

`inputs.sha256` and `plan.md` are unchanged. `run.py check` now skips the pins of the two guides, `tools/whale-minutes.md` and `tools/whale-north.md`, which no program reads. The second is skipped for the same reason, although it had not changed. The new command `run.py guides` compares both pins with the text at `8eceb7bbb2`. The other 23 pins, every table and program among them, must still match. The documented commands now score `OUT` directly, where `cp -r OUT results` had put the tables in the wrong folder.

The whole documented sequence was run again from a fresh download. The replayed tables, score, recount, Blake replay and second check equal the published ones. No rule, score or verdict changed.
