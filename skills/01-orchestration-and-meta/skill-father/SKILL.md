---
name: skill-father
description: Creates, updates, corrects, merges and audits Claude skills (SKILL.md plus linked files) against one standard, and scores them out of 10. Use when the user asks to write a new skill, change or fix a skill, review or audit skills, merge duplicate skills into one, shorten a skill, or says a skill is not being called, is called wrongly, or is too long.
---

# skill-father

Guards the skill standard. Every create, edit, correction or merge goes through here.

## Map (read this, then open only the file you need)
| Need | Open |
|---|---|
| The rules a skill must satisfy (limits, description recipe, freedom levels) | `standard.md` |
| Score a skill out of 10 and write the audit table | `audit-rubric.md` |
| Fill-in skeletons: strict, guided, open, umbrella, linked file | `templates.md` |
| Fold several skills into one umbrella without losing content | `merge-playbook.md` |
| Make it work on Opus, Sonnet, Haiku, Fable and low effort | `model-portability.md` |
| Mechanical checks (lines, description, navigation, links) | `python -I scripts/audit_skill.py <skill-dir> ...` |

## Pick the mode first
| User intent | Mode | Freedom |
|---|---|---|
| "write / make a skill for X" | CREATE | guided |
| "change / add / fix this skill", "it did the wrong thing" | UPDATE | guided |
| "review / audit / rate my skills" | AUDIT | open: any scope, but fixed table |
| "too many skills for X", duplicates | MERGE | strict: follow `merge-playbook.md` |
| "skill is not called" or "called when it shouldn't" | TRIGGER-FIX | strict: description only, then re-test |

State the mode in one line, then copy this checklist into your reply and tick it as you go.

## Checklist (all modes)
- [ ] Mode and target skill(s) named
- [ ] Read the target in full, plus its linked files (never edit from the description alone)
- [ ] Run `scripts/audit_skill.py` on it and keep the output
- [ ] Decide freedom level (strict / guided / open) and write it in the skill
- [ ] Make the change against `standard.md`; delete what Claude already knows
- [ ] Re-run the audit script; every FAIL line cleared, every WARN accepted or fixed
- [ ] Test: give 3 prompts (one should trigger, one near-miss should not, one with a different wording) and say which skill would load
- [ ] Report: before/after table, what was removed, what needs the user's decision

## CREATE
1. Ask at most two questions, only if the answers change the design: who triggers it (words they actually type), and what must never go wrong.
2. Find a skill that already covers it: `ls ~/.claude/skills` and read descriptions. If one exists, UPDATE or add a linked file to it instead of creating a new skill.
3. Choose the shape: one file under about 150 lines, or `SKILL.md` as a map plus linked files (see `templates.md`).
4. Write the description last, from the real trigger words (`standard.md` section 2).
5. Write only what Claude would get wrong without the skill: project facts, order of steps, exact formats, traps found in practice. Do not write general advice, definitions or library tutorials.
6. Run the checklist above.

## UPDATE and corrections
- A correction from the user ("you did X, I wanted Y") becomes one line in the skill at the exact step that failed. Never append a story. If the same step already has a rule, rewrite that rule.
- If a fix needs more than about 10 new lines, put it in a linked file and add a row to the map.
- After the change, check no rule now contradicts another (grep the skill for the same noun).
- Record nothing about this session inside the skill (dates of today, names of chats).

## AUDIT
Use `audit-rubric.md`. Score each skill, then list the three cheapest fixes. For many skills: run the script over the folder first, then read only the worst ten in full. Say what you did not read.

## Never
- Never rename or delete a skill without saying which other files name it (CLAUDE.md, `decider`, other skills, hooks).
- Never exceed 500 lines in `SKILL.md` or 1,024 characters in the description.
- Never copy a third-party skill in unread. Read every line first; skill text runs with the user's permissions.
- Never put secrets, tokens or real personal data in a skill.
- Never claim a skill "works" without the three-prompt test.
