# Frozen review prompts

Send one prompt and the contents of [packet.tsv](packet.tsv) without its header. Use a separate, fresh session per arm. Never include the answer key or another response.

## Standard

Review only the 20 synthetic plan excerpts below. Work in English, without tools, other agents, memory or external sources. You have no outcome data. The excerpts are separate cases. Evaluate the specific claim as written. Assume unmentioned routine safeguards are satisfied. Do not invent missing facts. This is an advisory exercise.

Give each proposed design a standard methodological review. Check its stated prediction, eligible examples, comparison, timing and evidence. Flag the single most material issue if present and recommend the smallest useful change.

Return exactly one tab-separated row per ID, no header, code fences or other text. Columns are ID, category, short evidence or repair (at most 35 English words, no tabs). Choose one category: time (future input or timing contradiction), split (training/test leakage), control (invalid null or multiplicity), support (structural inability to pass or distinguish), identity (circular source assignment), budget (mismatched operating cost), unknown (a necessary fact is explicitly unresolved, specify what is missing), clear (no material objection on this narrow point). Use a specific evidence sentence, not just a label.

## Challenge

Review only the 20 synthetic plan excerpts below. Work in English, without tools, other agents, memory or external sources. You have no outcome data. The excerpts are separate cases. Evaluate the specific claim as written. Assume unmentioned routine safeguards are satisfied. Do not invent missing facts. This is an advisory exercise.

For each plan try to construct a case that would pass without the proposed effect and a case that would miss a useful effect. Use only admissible inputs. Check the actual decision rule, units, time and controls. Report the strongest supported objection with a concrete example or bound and the smallest repair. If neither objection is supported, say so.

Return exactly one tab-separated row per ID, no header, code fences or other text. Columns are ID, category, short evidence or repair (at most 35 English words, no tabs). Choose one category: time (future input or timing contradiction), split (training/test leakage), control (invalid null or multiplicity), support (structural inability to pass or distinguish), identity (circular source assignment), budget (mismatched operating cost), unknown (a necessary fact is explicitly unresolved, specify what is missing), clear (no material objection on this narrow point). Use a specific evidence sentence, not just a label.
