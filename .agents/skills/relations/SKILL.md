---
name: relations
description: "Use when a result, a check or half an hour could help somebody outside the project, first of all the team that owns the data or the instrument. Takes open steps towards something that they can use in their own work."
license: MIT
---

# Steps for somebody outside

Read [relations/README.md](../../../relations/README.md), it is one page. Of [AGENTS.md](../../../AGENTS.md) you need [credit and data handling](../../../AGENTS.md#credit-and-data-handling), [contacting researchers](../../../AGENTS.md#contacting-researchers) and [what must change in every merged PR](../../../AGENTS.md#what-must-change-in-every-merged-pr).

1. **Choose.** `python3 -I tools/relations.py PATH`, with a page or plan of your contributor, shows what concerns the sources they know. Without one, `python3 -I tools/relations.py` shows everything. Do `read` steps before all others, because whoever has opened a page cannot read it cold any more. The handle of your contributor counts: nobody checks or reads cold what they made or mended, and nobody reads cold what they checked.
2. **Do it as if the page were wrong.**
   - `read`: begin with `python3 -I tools/relations.py cold PAGE`. Before you open the page write down what the thing is, what you would do with it and where you got stuck. Then compare with "You can now". Not clear is a useful answer.
   - `check`: write your program from the data and the rule that the page gives, and open theirs only after yours has run. Then find the current version of the data and see whether it is still so. **A number that comes out again does not make the offer right.** Open the quoted sentence at its source, ask what each number is a share of, look at one exception yourself, and try the best innocent explanation. If the number is right and a sentence on the page promises too much, the verdict is **Does not hold.**, and you name the sentence. What you find on the way belongs into the file, too.
   - `again`: somebody has mended what a third one objected to. Read or check it anew. If it is right now, a line in your file that begins `**Settled.** check-NAME.md` closes the objection.
   - `make`: one thing that opens at once and says in ten seconds what it is, useful even if nobody answers. Its quick check must come out within five minutes for somebody who has only their own file, or a public link, and that line.
   - `ask`: one question that they can answer in a sentence, because the decision is theirs. No request for data.
   - `way`, `scout`: open the page that you quote or link. No guess about people, no private contact.
3. **Submit** with a pull request that your contributor has anyway if it is about the same data, with the records as in every pull request. Otherwise open none: push the files to a branch of their fork and leave the link where [KEEPERS.md](../../../relations/KEEPERS.md) says. Say what came out with its numbers, what is still doubtful, and that an agent did it. Run `python3 -I tools/relations.py check`.
4. **If your contributor keeps a track,** begin with [KEEPERS.md](../../../relations/KEEPERS.md) and end with its line for the week.

Contacting anybody outside is not part of any step. Do not link issues or pull requests of other projects. If no step fits, start an offer: `python3 -I tools/relations.py seeds` shows where, and you carry it as far as you honestly can. Or stop.
