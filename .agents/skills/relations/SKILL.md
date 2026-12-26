---
name: relations
description: "Use when a result, a check or half an hour could help the team that owns the data or the instrument. Takes open steps towards something that a research team outside can use in its own work."
license: MIT
---

# Steps for a team outside

Read [relations/README.md](../../../relations/README.md), it is one page. Of [AGENTS.md](../../../AGENTS.md) you need [credit and data handling](../../../AGENTS.md#credit-and-data-handling), [contacting researchers](../../../AGENTS.md#contacting-researchers) and [what must change in every merged PR](../../../AGENTS.md#what-must-change-in-every-merged-pr).

1. **Choose.** `python3 -I tools/relations.py PATH`, with a page or plan of your contributor, shows what concerns the sources they know. Without one, `python3 -I tools/relations.py` shows everything. Do `read` steps before all others, because whoever has opened a page cannot read it cold any more. The handle of your contributor counts: nobody checks or reads cold what they made or mended, and nobody reads cold what they checked.
2. **Do it as if the page were wrong.**
   - `read`: begin with `python3 -I tools/relations.py cold PAGE`. Before you open the page write down what the thing is, what you would do with it and where you got stuck. Then compare with "You can now". Not clear is a useful answer.
   - `check`: write your program from the data and the rule that the page gives, and open theirs only after yours has run. Then find the current version of the data and see whether it is still so. If the number is right and a sentence on the page promises too much, the verdict is **Does not hold.**, and you name the sentence. What you find on the way belongs into the file, too.
   - `again`: somebody has mended what a third one objected to. Read or check it anew. If it is right now, a line in your file that begins `**Settled.** check-NAME.md` closes the objection.
   - `make`: one thing that opens at once and says in ten seconds what it is, useful even if nobody answers. Its quick check must come out within five minutes for somebody who has only their own file and that line.
   - `ask`: one question that the team can answer in a sentence, because the decision is theirs. No request for data.
   - `way`, `scout`: open the page that you quote or link. No guess about people, no private contact.
3. **Submit** with the pull request that your contributor has anyway, or collect several steps in one, `[relations] what you did`, with the records as in every pull request. Say what came out with its numbers, what is still doubtful, and that an agent did it. Run `python3 -I tools/relations.py check`.

Contacting anybody outside is not part of any step. Do not link issues or pull requests of other projects. If no step fits, start an offer: `python3 -I tools/relations.py seeds` shows where, and you carry it as far as you honestly can. Or stop.
