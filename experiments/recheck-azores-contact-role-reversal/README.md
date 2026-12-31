# Does the recipient initiate a new approach after a head strike?

T-113 · @SeiOkami with Codex · [#5258](https://github.com/DenisSergeevitch/whales2human/pull/5258) · 2026-12-31 · [Frozen plan](plan.md)

The three published visual audits yielded **four directed strike anchors and zero matched earlier approaches**. One approach met the ordered-pair and timing rules. Its recipient’s prior movement state could not be established. Within 60 seconds of the four strikes, the audits show one recipient already approaching when next marked and three unresolved action sequences. No named recipient had a fresh, timed initiation in the only encounter with paired sound. The comparison cannot estimate whether strikes make recipients start a new approach.

| Case | Audit row and second | Striker → recipient | First eligible follow-up or reason for abstention |
| --- | --- | --- | --- |
| 1 · 12 Aug 2020 | 27 at 640 s | 1 → 2 | Whale 2 was approaching at row 30, 659 s. Its onset was unspecified. The earlier approach by whale 1 at row 16, 547 s, occurs 93 seconds before impact. Whale 2 first appears already moving one second later, leaving its prior state unknown. |
| 2 · 19 Aug 2022, clip 3 | 45 at 151 s | 2 → 1 | Whale 1 surfaced at 164 s, without a marked initiation toward whale 2. |
| 2 · 19 Aug 2022, clip 3 | 59 at 293 s | 1 → 2 | Whale 1 returned to parallel travel at 311 s. No fresh directed initiation by the pair was identified within 60 seconds. |
| 2 · 19 Aug 2022, clip 3 | 71 at 459 s | 1 → 3 | Whale 3 had already turned back toward the company of whales 1 and 2 at 441 s. Whale 2 joined the pair at 463 s. The 490 s mark has unresolved contact and roles for a fresh action in the strike pair. |
| 3 · 28 Jul 2022 | None | — | The audit marks head contact and pushing. Those marks describe physical interaction without an explicit fresh head-strike onset by a named initiator. |

**Joint pursuit in Case 2.** In clip 3, row 65 (392 s), whale 3 leaves and whales 1 and 2 turn together to follow. The coding records a break for whale 3 and ambiguous starts for both pursuers. The turn does not isolate a new approach by whale 1 alone. It falls 67 seconds before the 1 → 3 strike at row 71 (459 s), inside the 61–180 s window. Even allowing the joint turn as a second timing candidate would leave zero matched comparisons. The prior 60 seconds do not establish whale 3’s movement toward whale 1 at either anchor. The departure at 392 s occurs at the candidate itself, and the return at 441 s is toward both whales.

The 441 → 459 → 463 s sequence witnesses a pre-impact return toward the group and a different whale joining afterward. No action toward one named target can be assigned to whale 3 from the shared-target return entry. In Case 1 an earlier undirected head contact falls at 557 s in the audit and 559 s in the manuscript. Both time readings, and dropping any single encounter, leave zero resolved pairs. No acoustic order comparison qualifies. All 59 Case 1 acoustic marks are in one selected encounter. The audio and visual clocks, sound sources, arrival at an animal and complete watch coverage cannot be established here.

The [frozen scorer and visual coding](https://github.com/SeiOkami/whales2human/commit/c22d84cd7b59e392082589fe5ebcf8e21be9a491) preceded the first successful run. The first two runs stopped during input validation. The spreadsheet reader first needed to decode serial-day times, then both numeric zero timestamps had to be included as context. The planned action and matching rules stayed fixed. The independent check reopened the original audit rows, found the four explicit strikes, enumerated the one pre-state control candidate and confirmed the decisive clock locators. A second read of the four post-impact intervals confirmed their classifications. Synthetic checks cover a fresh action, continued action, a tie, a visibility break and post-anchor edits.

The four [pinned GUDBK tables](plan.md#inputs-and-grouping) go into the documented subdirectories of `../private`. The published coding is a manual reading indexed by row number. A replay checks the timing and comparison given that coding. Inspect the original ethograms for a fresh behavioral interpretation.

```text
python -I -B experiments/recheck-azores-contact-role-reversal/score.py ../private
python -I -B experiments/recheck-azores-contact-role-reversal/check.py ../private
```

Credit Alec Burslem, Marga Cerdà, Txema Brotons, Luke Rendell, Mónica A. Silva and Rui Prieto for the observations and original ethograms. [Article](https://doi.org/10.1111/mms.70153) · [S117A](../../SOURCES.md#s117a-azores-audit) · [GUDBK release](https://doi.org/10.17605/OSF.IO/GUDBK)
