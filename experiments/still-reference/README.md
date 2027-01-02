# T-5072 Which coda label departs from earlier still windows?

**Inconclusive.** Both sides of six pairs on three dates have
earlier references, below eight on four required. On those same
six pairs, choosing the most similar histories gives a difference
of -1.137 m. Choosing the most recent eligible ones gives +3.282 m.
One change of reference can reverse the sign.

31 December 2026, @TeaOwl with Codex,
[#5410](https://github.com/DenisSergeevitch/whales2human/pull/5410).
[Plan](plan.md), [later challenge](addition.md),
[listener guide](../../theories/current/listener-summary.md).
All dates and original outcomes were already used.

## What changed in the comparison

In [#5159](../../theories/failed/still-bouts.md) the pressure record
stayed within a two-metre range for 30 seconds before each coda
end. Project that depth change forward another 30 seconds.
Positive residual means deeper than projected, even if the tag rose.
Across 15 pairs the residual after a coda labelled as another
whale's exceeded that after one labelled as the wearer's by 2.677 m.
[#5240](../depth-components/README.md) attributed 2.054 m of this
difference to larger upward deviations after wearer-labelled calls.
[#5300](../../theories/failed/still-matches.md) varied the call pairs.
Here we keep them fixed and add an earlier reference for each call.

Choose an earlier still window on the same tag with no coda listed
in its preceding 30 s. Require similar depth and prior change,
and agreement on whether the tag was shallower than 10 m in the
last two minutes. This is a coarse dive phase proxy. Subtract the
reference residual from each call residual before comparing labels.
Also split each residual into positive metres above and below the
projection before subtracting the corresponding reference component.

| Rule | Pairs / dates | Other minus wearer before adjustment | After adjustment | Wearer excess above | Other excess below |
| --- | ---: | ---: | ---: | ---: | ---: |
| Most similar | 6 / 3 | +0.793 | -1.137 | +0.283 | -0.847 |
| Drop phase agreement | 8 / 4 | +1.280 | -0.451 | +0.070 | -0.613 |
| No listed call in reference follow-up | 6 / 3 | +0.793 | -2.126 | -0.533 | -0.847 |
| Most recent eligible | 6 / 3 | +0.793 | +3.282 | -0.036 | -0.740 |
| Remove flagged pairs | 5 / 3 | +0.944 | -0.847 | +0.349 | -0.852 |

All entries are metres. The last two columns test separate predictions.
They omit the other two components and do not sum to the adjusted
difference. The planned wearer excess above projection is positive
and larger than the other excess below, but falls to -0.015 m without
19 March and -0.843 m without 26 March. The sign requirement fails
even apart from limited coverage. All numbers use equal dates after
averaging within tags and then within dates.

Of 30 call windows on six tags, 16 have references. Nine pairs lack
one or both. Requiring no intervening return shallower than 10 m
leaves four singles and zero pairs. The six primary pairs use eleven
distinct reference seconds. On 19 March and 31 March 2015 only one
pair each qualifies. Four qualify on 26 March. Neither 2 March nor
the two views on 29 April 2014 contribute a complete pair. Leaving
one contributing date out gives -2.439 to +0.655 m adjusted.
Overlapping windows do not add independent evidence.

## One reference is enough

In a [post-score search](check.txt), changing only the earlier window
for line 1290 on 078a from second 185 to 318 raises the matching
cost from 0.305508 to 0.316803. The reference residual changes from
+0.025 to -4.853 m. The adjusted mean moves from -1.137 to +0.489 m.
Both references are at least a minute apart. Of 2,943 single changes,
60 reverse the sign, including 30 of 2,160 at least 60 seconds from
every chosen reference on that tag. These are overlapping choices,
not independent trials. For the wearer upward contrast alone, changing
line 1919's reference from 8546 to 8895 gives -0.147 m instead of
+0.283 m. These outcome-selected examples diagnose sensitivity.

## Replay

Use Python 3.11+, NumPy and SciPy from the repository root. Place
the [pinned files](../still-listener-coda/plan.md#who-qualifies) in
external DATA/S19A and DATA/S06. Use the retagged CSV and prh10 MAT
files for sw14_119a/b and sw15_061b, 078a, 085a and 090a.
No manual steps.

~~~
python -I experiments/still-reference/reference.py DATA
python -I experiments/still-reference/check.py DATA
~~~

[Results](result.txt) give losses of support by line. Single rows
give line, role, number eligible, chosen second, call and reference
residuals and adjusted upward and downward components. Pair rows
give lines, reference seconds, both components for other then wearer,
raw and adjusted difference. Summaries give pairs, dates and distinct
references before those six measurements. The [check](check.py)
recounts windows by direct pressure slices and excluded integer
seconds, verifies all candidate counts and selected times and
recomputes the primary contrasts with direct weights. It shares
the input and repair routines. The raw replay verifies the 30
published trends and subsequent changes within one micrometre.
It takes the pair manifest as given.

The Dominica Sperm Whale Project collected the records.
[Assayag, Gero, Paradise and Diamant, S19A](../../SOURCES.md#s19a-retagged-deployment)
reannotated the codas (2026, separate terms unclear, local analysis).
[Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) supply
the pressure data (2024, v2, CC BY 4.0). Credit @stanislavliepa for
the paired sample and @ivan-magda for the component comparison.
Labels may reflect loudness, overlapping marks or shared sources.
An unmarked interval need not be silent. No identified listener or
verified arrival. New synchronized recordings need independent
source assignment and earlier same-dive comparison windows.
