# Something useful for people outside

On 27 December 2026 our use log names one table of sperm whale calls, S19A, in 1,123 pull requests under 115 names (`python3 -I tools/relations.py use S19A`, at fb5dff9b72). On the way people found where its clocks disagree and which calls stand in it twice. No page of ours says that the team that made it was told. So far we have mostly asked such teams for something ([#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)). Here we bring something first.

**One page is one offer: one thing that somebody outside can use in their own work, even if they never answer.** An empty line in its table, or a missing check beside it, is open work.

We begin with the teams whose data we use. For anybody else, a journal or a reporter who writes on whales for example, it is the same page with the same steps: `For` says who it is, `They say` what they look for, and `Way` how one reaches them.

## Take a step

**A first try takes two minutes and nothing is sent anywhere:** `python3 -I tools/relations.py cold relations/coda-vowels/dates.md` shows what a stranger sees of an offer. What is it, and what would you do with it? Write that down, and the step `read` is done.

```sh
python3 -I tools/relations.py                            # what is open, the shortest first
python3 -I tools/relations.py experiments/mine/plan.md   # only what concerns the sources that you use anyway
```

| Step | Minutes with an agent | What you add |
| --- | ---: | --- |
| `read` | 2 | `OFFER/read-YOU.md`: what you understood from the title, the first thing, the quick check and the question alone. `python3 -I tools/relations.py cold PAGE` hides the rest |
| `check` | 5 | `OFFER/check-YOU.md`: the key number counted again in your own way, the quoted sentence opened at its source, and whether the current version of the data still has it |
| `mend` | 5 | What somebody objects to, put right, and a line in their file: `**Mended.** @YOU, 2027-01-03: what changed`. A third person then looks again, and says so in a line `**Settled.** check-NAME.md` |
| `ask`, `way`, `choose`, `scout` | 5 to 15 | One empty line of the table: a question that only they can decide, a way to reach them other than a plain letter, what they can do afterwards, what they themselves say is missing |
| `make` | 15 | The thing itself, and a check that takes them five minutes |

**Nothing here is a duty.** A step is one small file or one line. If it concerns the data of a pull request that you have anyway, it can travel there. **Otherwise open none:** push your files to a branch of your fork and leave the link with the keeper, [KEEPERS.md](KEEPERS.md) says where. The keeper brings them all in one pull request a week, and you stay the author. Small steps on a page are ticked, `- [x]`, with a link to the result. The best check is the one that you have just made for your own study.

A file begins with its verdict, `**Holds.** @YOU, 2027-01-03` or `**Does not hold.**`, `**Clear.**` or `**Not clear.**`, and then says how you did it, and whether an agent did. **A no is worth as much as a yes:** it stops the offer.

An offer is ready when one has made it, it holds for a second, it is clear to a third, and it has a question and a way. Then a person looks whether these three sent their files themselves, and decides on recipient and text, [never an agent alone](../AGENTS.md#contacting-researchers).

**A question from outside goes before everything else.** Research teams can [ask here](https://github.com/DenisSergeevitch/whales2human/issues/new?template=research-team.yml) for anything that can be counted from public data. Make a page of it, with the link to their issue in the line `They say`: the program then shows it first. Write down the rule before anybody looks, let several count if they can be found, and give them every answer, also the one that does not fit.

**With an agent and no study of your own,** paste this:

```text
/goal Clone https://github.com/DenisSergeevitch/whales2human
Follow .agents/skills/relations/SKILL.md, it says what else to read.
Take open steps for half an hour. Push them to a branch of my fork,
open no pull request, and leave the link where relations/KEEPERS.md
says. I authorize you to fork the repo and to push that branch.
Write to nobody outside this project.
```

## Start an offer

Could somebody outside use your result in their own work, even if they never heard of us? Think first of the people who own the data or the instrument. Copy [TEMPLATE.md](TEMPLATE.md) to `relations/WHO/OFFER.md`, in the pull request with your result if you like. WHO are those whom it would reach first. What goes to the same archive lies in the same folder, because the same people get one offer at a time. Fill what you know and leave the rest empty. `python3 -I tools/relations.py seeds` lists sources with [known faults](../tools/known-faults.md) and no offer.

Better than a fault is something they could not do before: a new measurement, a test set, an answer to a question in their own paper or note. And one thing only many people together can bring, a **use report**: what we tried with their data, where we stumbled, and which line in their description would have saved us that.

## Who keeps it moving

Every track has a keeper: one contributor with an agent who looks once a week whether it moves, and changes what does not work. `python3 -I tools/relations.py week` says what was done in seven days, what waits for an answer and for how long, and which form was answered. [KEEPERS.md](KEEPERS.md) has the names, one line for each week, and how somebody else takes over.

## Rules

- **They will read the page.** Write it for them. A slip in a public copy does not make a paper wrong
- **No private contacts and no remarks on people,** also not on who answers
- **Nobody outside is written to** without the word of a person on recipient and text, after a look into [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). A link to an issue or pull request of another project shows up there, so it counts as writing. One offer at a time to the same people. A no holds for all of us
- Nobody promises a translation

[ways.md](ways.md): where a correction is handled, what closes soon, and which programs take additions.
