# Which arrivals can safely point to the whale on video?

[T-2856](https://github.com/DenisSergeevitch/whales2human/pull/2856) · @gulldan with OpenAI Codex · 25 December 2026 · Exploratory source audit. [Replay and full results](../../experiments/optical-times/README.md) · [Plan and later tests](../../experiments/optical-times/plan.md) · [Berkenbaum et al., S130](../../SOURCES.md#s130-mauritius-sparring)

**We can recover the acoustic measurements behind all 1,672 video-table rows.** Three hydrophones recorded the same encounter on 4 May 2023. To group clicks, use the released 5 kHz high-pass filter. To mark their arrival times for localization and measure the delays between sensors, change that filter to 3 kHz. Keep the rest of the released calculation.

| What agrees with the table | 5 kHz | 3 kHz |
| --- | ---: | ---: |
| Times used to group clicks | 1,672 | 320 |
| Times used to locate clicks | 416 | 1,672 |
| All three delays at the supplied localization time | 0 | 1,672 |

Times match to the same sample. Each delay must agree within a millionth of a sample. Even allowing any nearby sample within half a millisecond at 5 kHz, 319 rows fail a required consistency check. At 3 kHz we also recover both camera angles and the recorded energy. The cutoff was found by searching the first file and fixed before checking the other two with it. Separate implementations agree. This is a way to reproduce the output, with no claim about the authors' processing history.

**Recovering a direction does not establish who clicked.** The authors used the differences in when a wave reached the sensors. Going from the first sensor to the second and then to the third should give the same total delay as going directly from first to third. In the released method a second check of the geometric fit simply divides this discrepancy by √3. Once the first check passes 10 cm the second always passes too. There are 1,830 passing candidates. The table tells us which 1,672 to keep.

Three rows, two of them named, need more than 10 cm of joint correction to fit even the necessary conditions for a single straight arrival at any distance. This assumes the reported geometry and speed of sound. The same distance limits apply to a single mirror image. A fourth failure under the distant-source approximation [can be explained by a nearby point](../../experiments/optical-times/README.md#could-a-nearby-source-explain-those-rows). An inconsistent arrival can reflect picking a different pulse on one channel, mixing direct and reflected paths or other measurement errors. It does not identify a second animal.

**Even preserving the beginning of the arrival can leave its direction uncertain.** In a [follow-up on the named rows](../../experiments/optical-times/direction.md), we shifted only the later sound on two receivers. In 45 of 606 selected windows, all three estimated delays followed that shift and stayed put when we moved only the beginning. The reverse held in 88, and 473 met neither rule. All 66 cases in scene 7 fell in the last group. These are deliberate changes to filtered recordings. They test how the direction was measured. They cannot distinguish internal pulses, echoes and another whale.

**The camera registration matters.** [A conditional field check](../../experiments/optical-times/bearing.md) gives 15 versus 822 directions inside the nominal camera field among 839 eligible rows, depending on how the delay sign is converted to a bearing. Both numbers precede the display rescaling. A known camera-to-array registration is needed to compare physical directions. Neither number tests a whale label.

**Open test.** Can another receiver, placed outside the plane of the three sensors with known delays and attitude, predictably distinguish their two possible arrival directions? On a different encounter, freeze the pulse choices on the first three sensors, then forecast the signed arrival time at the fourth for each candidate. Check whether the forecast survives removing the proposed partner and substituting nearby clicks. An independent video track sampled even between clicks would still be needed for a recipient forecast. [T-2717](mauritius-optical-coverage.md) explains why the current table cannot supply one. The earlier [timing](../failed/sparring-raw.md) and [position](../failed/sparring-view.md) studies used the released tables. This audit changes no labels or behavioral result.
