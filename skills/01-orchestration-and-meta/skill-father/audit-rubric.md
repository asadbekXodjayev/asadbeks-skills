# Audit rubric

Contents: 1 Scores · 2 Output table · 3 Cheap-fix order

## 1. Score each skill out of 10 (add the points)
| Area | Points | Full marks when |
|---|---|---|
| Trigger | 2 | description says what and `Use when` with real words; under 1,024 chars; no clash with a neighbour |
| Structure | 2 | under 500 lines; navigation block in first 100 lines; linked files one level deep, each with contents line |
| Precision | 2 | every paragraph passes the "would the model get this wrong without it" test |
| Freedom fit | 1.5 | level written down and right for the risk (strict for money/data/reports, open for review/research) |
| Multi-step safety | 1 | checklist or loop where steps depend; irreversible step has a confirm |
| Model portability | 1 | no vague "use judgment" in strict parts; no dependence on long implicit reasoning (see `model-portability.md`); examples concrete |
| Accuracy | 0.5 | every named path, command, tool, version exists now |

Cap: 5 if the description has no trigger; 6 if over 500 lines; 4 if it has secrets or unverified commands that change data.

## 2. Output table
| Skill | Lines | Score | Freedom now -> should be | Worst problem | Fix (size S/M/L) |
Then: what was not read, and the decisions needed from the user.

## 3. Cheap-fix order
1. Description (S): add trigger words, shrink under 1,024.
2. Navigation block (S).
3. Cut generic text (M): usually 30–60% of lines.
4. Split by case into linked files (M).
5. Merge neighbours into an umbrella (L): `merge-playbook.md`.
6. Add strict template where output is money, report or irreversible (M).
