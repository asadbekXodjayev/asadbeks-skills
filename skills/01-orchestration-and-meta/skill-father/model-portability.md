# Model and effort portability

Contents: 1 Rules · 2 Test matrix

## 1. Rules
A skill is read by Opus, Sonnet, Haiku and Fable, at low or high effort. Write for the weakest reader and the lowest effort that will use it.
- Strict parts: numbered steps, exact commands, exact output layout. Smaller models skip implied steps.
- Put the rule where the action happens, not in a preamble. Smaller models forget distant rules.
- State conditions as tests ("if the file is over 300 lines"), not judgments ("if it is large").
- One decision per sentence. Avoid chained "unless... except... but if...".
- Give one default, not a menu. Menus are for the user, not the model.
- Show the output once in a concrete example; do not describe it in prose.
- Open parts: give barriers (scope, size, a "Not checked" line), since a strong model will otherwise expand without limit and a weak one will stop early.
- Do not tell a model which model to be; say "if you cannot run X, say so" instead.
- Do not rely on long hidden reasoning for correctness. For strict skills add a verification step that checks the result by running something.
- Keep the top 100 lines self-sufficient: a model at low effort may stop reading there.
- No emphasis inflation (ALL CAPS everywhere): reserve MUST/NEVER for 3–6 real rules.

## 2. Test matrix
For a skill that matters, run the three prompts from the checklist on Sonnet and Haiku (cheap) and once on Opus. Compare: did it load, did it open the right linked file, did it follow the output layout, did it tick the checklist. Fix the step where the weakest one failed.

For a skill with a multi-step procedure, also run it end to end: give a Haiku agent the skill folder and 3–4 real, unseen inputs, tell it to follow the skill exactly without asking questions, and have it report its outputs plus every line that was unclear or contradicted another, quoted. The weakest model finds the ambiguities; fix each at the line it quotes, then re-run the same inputs to confirm the scores moved.
