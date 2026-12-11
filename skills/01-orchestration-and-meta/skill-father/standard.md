# The skill standard

Contents: 1 Limits · 2 Description recipe · 3 Navigation block · 4 Linked files · 5 Freedom levels · 6 Multi-step skills · 7 What to cut · 8 Naming

## 1. Limits (hard)
- `name`: lowercase letters, digits, hyphens; at most 64 characters; equals the folder name. No `anthropic` or `claude` in it.
- `description`: at most 1,024 characters, no angle brackets, one paragraph. Target 250–450.
- `SKILL.md` body: under 500 lines. Target 80–200. Anything past that moves to a linked file.
- Linked files: one level deep only. `SKILL.md` links to them; they do not link to further files.
- A linked file over 100 lines starts with its own contents line.

## 2. Description recipe
Third person, two parts, in this order:
1. What it does, in one sentence, with the main verb.
2. `Use when` + the situations and the words people really type (verbs, file types, error phrases, tool names). Add a near-miss only if confusion with a neighbour is known.

Good: "Reads and rewrites .xlsx workbooks with formulas and formatting. Use when the user asks for a spreadsheet, Excel file, .xlsx or .csv output."
Bad: "A helpful skill for working with data." (no trigger), or "I can help you..." (first person).

If the skill is being missed, add the missing trigger words. If it fires wrongly, remove broad words and add the exclusion. Change the description only, then re-test (TRIGGER-FIX mode).
Mention in the description the 1–2 neighbours it must not be confused with only when the neighbour exists.

## 3. Navigation block (first 100 lines)
Claude may read only the top of a file. Put this directly under the title:
- a table or list: `need -> section or linked file`, using the exact heading names;
- the mode/freedom level line;
- for multi-step skills, the copy-and-tick checklist.
A reader who stops at line 100 must still know where to go.

## 4. Linked files
Use for: reference tables, long templates, examples, per-variant details, scripts.
- Name by content (`reference-money.md`, `template-report.md`), not `file2.md`.
- Link from the map table with the condition: "when X, open Y".
- Scripts: say whether to run them (`python -I script.py`) or read them. Prefer running; the output costs less context than the source.
- Never make the model read two linked files for one decision.

## 5. Freedom levels
Pick one per skill, or per section, and write it down.
| Level | Use when | Form |
|---|---|---|
| Strict | one right way; wrong output costs money, trust or data (prices, reports, deletes, migrations, read-only rules) | exact numbered pipeline, exact output template, a "Never" list, a verification step, no "use judgment" |
| Guided | a preferred pattern exists but the context varies | steps with the reason for each, a default, named exceptions |
| Open | many valid approaches (review, research, brainstorm) | goals and boundaries only: what to look at, what to avoid, what the answer must contain. Scope ladder: file, diff, module, whole app. |
For open skills set barriers, not steps: scope question first, a cap on size of the output, a required "what I did not check" line.

## 6. Multi-step skills
If more than 3 steps, or steps depend on each other:
- give a checklist the model copies into its reply and ticks;
- put the irreversible step behind an explicit confirm line;
- add a loop where it matters: run check -> fix -> run again, stop after 3 rounds and report.

## 7. What to cut
Delete: definitions, "Overview" and "Why this matters" paragraphs, library API tutorials, anything Claude does unprompted, motivational wording ("Iron Law", "no exceptions" without a concrete failure behind it), flowcharts that restate the steps, duplicated rules, dated or "planned" text that is not true now.
Keep: facts Claude cannot know (project, names, limits with their source file), traps and their symptoms, exact formats, order of operations, commands that were run and worked.
Test per paragraph: if the skill file were missing, would the model get this wrong? If no, cut.

## 8. Naming
Short, specific, verb or domain first: `excel-report`, `debug-bug`, `review-code`. Project skills get a prefix (`mi-`). One topic per name; if the name needs "and", it is two skills or an umbrella.
