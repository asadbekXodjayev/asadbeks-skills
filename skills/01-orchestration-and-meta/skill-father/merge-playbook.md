# Merge playbook (strict)

Contents: 1 When to merge · 2 Steps · 3 Reference fix-up · 4 Rollback

## 1. When to merge
Merge when two or more skills share the same user intent or trigger words and are used in the same session. Do not merge when the modes differ in risk (a strict money skill stays separate from an open brainstorm), or when the merged body would pass 500 lines even after trimming; then use an umbrella with linked files.

## 2. Steps
- [ ] 1. List members and read each in full, with its linked files.
- [ ] 2. Back up: copy the folders to `~/.claude/skills-archive/<date>/` (move, not delete, after the umbrella works).
- [ ] 3. Make the umbrella folder and `SKILL.md` from `templates.md` section 4. Description = union of the triggers, under 1,024 characters.
- [ ] 4. For each member: trim to its own content (remove duplicates against the other members and anything Claude knows), save as a linked file in the umbrella, add one contents line.
- [ ] 5. Shared rules go once into the umbrella body.
- [ ] 6. Fix references (section 3).
- [ ] 7. Run `scripts/audit_skill.py` on the umbrella. Test three prompts per member: each must load the umbrella and open the right linked file.
- [ ] 8. Only then move the old folders to the archive.

## 3. Reference fix-up
Search for the old names and update every hit: `~/.claude/CLAUDE.md` (auto-activation rules), project `CLAUDE.md`, `decider` (`SKILL.md`, `references/skill-catalogue.md`), other skills, plugin manifests, hooks. A merge is not done while an old name is still referenced.

## 4. Rollback
Move the archive folders back and restore the references. Keep the archive for at least one week of use.
