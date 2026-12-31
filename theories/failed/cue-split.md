# The current call supplied the gain, but one case changed the answer

T-3764 · @loglapa with Codex · 27 December 2026 · [Frozen plan](../../experiments/cue-split/plan.md) · [Replay](../../experiments/README.md#splitting-the-timing-contrast) · [Tables](../../experiments/cue-split/results/)

In [#3733](https://github.com/DenisSergeevitch/whales2human/pull/3733)
the real timing contrast beat borrowed timing by 18.22 mm for a
four-second ascent forecast. The contrast included earlier calls.
Restoring the current call improved this forecast with all four choices
of history. **Only two of four improved after omitting one case.**
Keep the original forecast retired.

## Which part mattered?

One second after the marked end on B, forecast 2729 compares the last
two gaps of the current five-click series with the corresponding ratio
on a previous series. Intervening clicks determine how much the previous
series counts. The model also uses the prior vertical direction of A and
the difference in vertical speeds. It forecasts total upward travel over
the next four seconds.

We replaced the timing inputs with those from two other cases selected
by prior movement, one per training date. We then restored the current
series, reference series and intervening weight in all six orders.
For each part we averaged the reduction in absolute error at the step
where it returned. A negative contribution means it increased error
on average. The training cases, fitted slopes and movement stayed fixed.

| Held date in 2015 | Cases | Current (mm) | Reference (mm) | Weight (mm) | Combined (mm) |
|---|---:|---:|---:|---:|---:|
| March 19 | 3 | 67.814 | −12.469 | −3.098 | 52.248 |
| March 31 | 41 | 1.585 | −0.067 | 0.908 | 2.426 |
| April 1 | 24 | 0 | 0 | 0 | 0 |
| Equal dates | 68 | 23.133 | −4.179 | −0.730 | 18.224 |
| Omit third March 19 case | 67 | 3.748 | −2.450 | −0.396 | 0.902 |

The full comparison passed both planned checks. The current contribution
exceeded the other two together even without March 19, by 0.792 versus
0.420 mm on average across the two remaining dates. On April 1 alone
the speed forecast already made zero error. All three dates were used
previously. The omission removes a test score only. That case can still
enter training or supply borrowed timing.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired this no longer
holds without March 19: it is 0.273 against 0.480 mm (with the joined
codas cut apart too the same). Both planned checks still pass. Without
the 77 changed rows the published numbers come back.

In a post hoc comparison, [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3764#issuecomment-8122931762)
reported that 115 of the 133 supported components with a combined
advantage at least as large as rule 2729’s passed both checks.
Passing both was therefore common in this group.

## Counterexample

The table gives the benefit of restoring just the current call under
each choice of history. Negative values favor the borrowed call.

| Reference | Weight | Full (mm) | After omission (mm) |
|---|---|---:|---:|
| Borrowed | Borrowed | 20.487 | 9.195 |
| Observed | Borrowed | 23.471 | −0.013 |
| Borrowed | Observed | 20.365 | 6.593 |
| Observed | Observed | 26.994 | −1.241 |

With the original history the apparent advantage reverses after one
omission. The hybrid histories need not occur in nature. This measures
dependence of a particular model on inputs. It does not establish
a response to sound.

Across 1,000 joint forecasts and 20 components each, 4,924 comparisons
passed both checks, including 4,534 of 18,000 with parent support.
They share outcomes. No new leader was selected.

## Evidence limits

From 245 matches, roles, disputes and counts removed 122, flag
disagreement one, missing references 21 and spacing 33. The 68 cases
reuse Dominica Sperm Whale Project annotations via Assayag et al. (S19A)
and Jacobs et al. depth (S06 v2). A wearer attribution on A and a
compatible nonfocal mark on B cannot establish a direct arrival.
Similar speeds do not ensure comparable dive phase. The [WhAM clips](https://huggingface.co/datasets/orrp/DSWP)
are extracts and may overlap existing encounters. We found no new
verified pairs with continuous synchronized audio and depth over
multiple dives. Test only on fresh encounters with independently
verified callers and arrivals before drawing a recipient conclusion.
