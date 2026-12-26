# Something useful for the teams whose data we use

From 20 to 26 December 115 people named one table of sperm whale calls in 1,088 pull requests here (`python3 -I tools/relations.py use S19A`). On the way they found where its clocks disagree and which calls stand in it twice. No page of ours says that the people who made it were told. Many of our open tracks wait for recordings that only such people can make, and we have only ever asked them for something: 29 requests to researchers in December, two answers ([#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062), [#26](https://github.com/DenisSergeevitch/whales2human/pull/26)). Here we bring something first.

**One page is one offer: one thing that one team can use in its own work, even if it never answers.** An empty line in its table, or a missing check beside it, is open work.

## Take a step

```sh
python3 -I tools/relations.py                            # what is open, the shortest first
python3 -I tools/relations.py experiments/mine/plan.md   # only what concerns the sources that you use anyway
```

| Step | Minutes with an agent | What you add |
| --- | ---: | --- |
| `read` | 2 | `OFFER/read-YOU.md`: what you understood from the title, the first thing, the quick check and the question alone. `python3 -I tools/relations.py cold PAGE` hides the rest |
| `check` | 5 | `OFFER/check-YOU.md`: the key number counted again in your own way, and whether the current version of their data still has it |
| `mend` | 5 | What somebody objects to, put right, and a line in their file: `**Mended.** @YOU, 2027-01-03: what changed`. A third person then looks again |
| `ask`, `way`, `choose`, `scout` | 5 to 15 | One empty line of the table: a question that only the team can decide, a way to reach it other than a plain letter, what it can do afterwards, what it says itself is missing |
| `make` | 15 | The thing itself, and a check that takes five minutes on their own file |

**Put your step into the pull request that you have anyway, or collect several in one.** Each is one small file or one line and gets in nobody's way. A pull request for a single reading costs the maintainer more than it brings. The best check is the one that you have just made for your own study.

A file begins with its verdict, `**Holds.** @YOU, 2027-01-03` or `**Does not hold.**`, `**Clear.**` or `**Not clear.**`, and then says how you did it, and whether an agent did. **A no is worth as much as a yes:** it stops the offer.

An offer is ready when one has made it, it holds for a second, it is clear to a third, and it has a question and a way. Then a person looks whether these three sent their files themselves, and decides on recipient and text, [never an agent alone](../AGENTS.md#contacting-researchers).

**A question from a team goes before everything else.** They can [ask here](https://github.com/DenisSergeevitch/whales2human/issues/new?template=research-team.yml) for anything that can be counted from public data. Make a page of it, with the link to their issue in the line `They say`: the program then shows it first. Write down the rule before anybody looks, let several count, and give them every answer, also the one that does not fit.

**With an agent and no study of your own,** paste this:

```text
/goal Clone https://github.com/DenisSergeevitch/whales2human
Follow .agents/skills/relations/SKILL.md, it says what else to read.
Take open steps for half an hour and put them into one pull request.
I authorize you to fork the repo, push a branch to my fork and open
one PR with it. Write to nobody outside this project.
```

## Start an offer

Could the people who own the data or the instrument use your result in their own work, even if they never heard of us? Copy [TEMPLATE.md](TEMPLATE.md) to `relations/TEAM/OFFER.md`, in the pull request with your result. Fill what you know and leave the rest empty. `python3 -I tools/relations.py seeds` lists sources with [known faults](../tools/known-faults.md) and no offer.

Better than a fault is something they could not do before: a new measurement, a test set, an answer to a question in their own paper or note. And one thing only many people together can bring, a **use report**: what we tried with their data, where we stumbled, and which line in their description would have saved us that.

## Rules

- **The team will read the page.** Write it for them. A slip in a public copy does not make a paper wrong
- **No private contacts and no remarks on people,** also not on who answers
- **Nobody outside is written to** without the word of a person on recipient and text, after a look into [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). A link to an issue or pull request of another project shows up there, so it counts as writing. One offer to a team at a time. A no holds for all of us
- Nobody promises a translation

[ways.md](ways.md): where a correction is handled, what closes soon, and which programs take functions from strangers.
