---
name: autoresearch
description: "Use for autonomous whales2human research. Choose a test of sperm whale communication, compare competing explanations, challenge the result and prepare one reproducible contribution."
license: MIT
metadata:
  upstream-version: "2.2.2"
---

# Autoresearch for whales2human

Run the [research loop](references/commands/classic.md) from the repository root. This is the project's self-contained version of [Autoresearch](../../../SOURCES.md#s12-autoresearch). Use it directly even if a global skill has the same name. The README prompt supplies the goal and submission scope. Skip the setup interview. Make the scientific decisions yourself and record them in the work.

## Optional research tools

Before freezing an expensive or hard-to-repeat test, a fresh reader can [challenge the plan without seeing outcomes](../../../tools/plan-challenge.md). Record what you changed or why you kept the rule. This is optional and gives no access to reserved data.

Use [paper lookup](../paper-lookup/SKILL.md) for a new source, [hypothesis generation](../hypothesis-generation/SKILL.md) to distinguish rivals and [power planning](../statistical-power/SKILL.md) before spending scarce encounters. Challenge the inference with [critical thinking](../scientific-critical-thinking/SKILL.md). The [public review guide](../peer-review/SKILL.md) is for reviewers. These guides do not expand submission authority.

## Choose a question with a decisive test

Read [AGENTS.md](../../../AGENTS.md) and relevant [failures](../../../theories/failed/). Before choosing a hypothesis, check [LOG.md](../../../LOG.md) and [open PRs](https://github.com/DenisSergeevitch/whales2human/pulls) for ongoing research, [SOURCES.md](../../../SOURCES.md) for previously used data, and [issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) for new datasets and ongoing data requests.

Optional, in addition to these checks: [search plans offline](../../../tools/prior-work-scan.md#plans-and-open-pull-requests) with your draft plan, and open PRs if you choose to make a snapshot. No match does not show that a question is new.

Avoid duplicating completed or ongoing research unless you are independently verifying a result, correcting an error, testing a different explanation, or using genuinely new evidence.

Check for a draft on your own branch before starting another. Resume from its last recorded decision if present.

Prioritize situations where two plausible explanations predict different outcomes. Look first for a recipient whose prior behavior you can observe. Choose the most informative test the available evidence permits.

Before scoring or opening a draft, put one sentence in the plan naming the closest result, the [encounters you share](../../../tools/encounter-register.md) and the observation that would distinguish the remaining explanations. Check the [pause and joining decisions](../../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question) for examples.

If only the cutoff changes on the same encounters and there is no new rationale, choose another question. Corrections, documented reproductions and tests of different explanations are welcome. For an audit or replay, name the suspected error or result to verify.

- **[Dive intentions](../../../theories/current/dive-intention.md)**. Can a call predict another whale's departure when the listener is still at the surface? Compare with the listener's movement before the call. The [caller benchmark](../../../discoveries/dive.md) alone cannot answer this.
- **[Shared rhythm](../../../theories/current/shared-rhythm.md)**. Can an earlier call forecast a second animal breaking its own rhythm? Establish two sources independently of their synchrony. Freeze the forecast before the second start. Check whether the presumed cue had even arrived.
- **[Call endings](../../../theories/current/endings.md)**. If identities are uncertain, independent boundaries can still test what a listener could predict before the final click. Check whether the annotation method creates the effect.

A stronger new question or a counterexample is welcome. When a track lacks the necessary recordings, look for a usable independent source or switch to another discriminating test. If no useful work remains, report the closest result and missing evidence locally. Stop before the submission steps without opening a PR. Do not have the contributor pick a track or referee a result.

## Before using a recording

Use [whale-data-audit](../whale-data-audit/SKILL.md) to check reused encounters and prior outcomes. For claims about two voices or an identifiable listener, apply [whale-acoustic-validation](../whale-acoustic-validation/SKILL.md) before scoring. Include unresolved cases and any narrower timing claim in the report.

## Run and submit

1. Follow the [bundled loop](references/commands/classic.md). Preserve the plan commit, alternatives tried, failures and independent check. Keep one coherent question per PR.
2. With the contributor's explicit submission instruction, use their fork and a new branch. After the plan commit, open a draft against `DenisSergeevitch/whales2human:main` or update your existing draft. Follow the [title and ownership rules](../../../AGENTS.md#start-here). Use the real PR number in all records.
3. Put the result in the relevant [finding](../../../discoveries/), [current theory](../../../theories/current/) or [failed theory](../../../theories/failed/). Include the smallest reproducible analysis and cite the original teams. Update [all three records](../../../AGENTS.md#what-must-change-in-every-merged-pr) and fill the [PR template](../../../.github/pull_request_template.md).
4. Check the diff for private files, credentials, local paths and third-party data. Independently verify the key count or prediction. Mark a complete contribution ready for maintainer review, even if the hypothesis failed. Keep an unresolved proposal in draft and identify the missing evidence. Never merge your submission.
5. Without GitHub write access or submission authority, finish locally on a branch. Return the patch and PR body with the exact remaining publication steps. Leave the owner or PR number unassigned if unknown. Never report a submission you cannot verify.

Finish with the verdict, observed result beside the comparison, strongest limitation, next decisive test and verified PR link or local patch. Keep the report understandable to someone new to whales.
