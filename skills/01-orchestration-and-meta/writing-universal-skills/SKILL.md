---
name: writing-universal-skills
description: Use when writing a new skill, editing an existing one, or auditing skills for harness lock-in — so the file reads correctly on Claude Code, Codex, Cursor, Windsurf, and any agentic AI. Trigger on "make this skill universal", "port my skills", "why won't this skill work in Cursor/Codex", authoring or reviewing a SKILL.md, or removing tool-name/plugin assumptions.
---

# Writing Universal Skills (harness-agnostic)

A skill is a playbook for *any* capable agent, not a script for one product. Claude Code, Codex, Cursor, Windsurf, and future agents all read the same file — write for the least-assuming reader. A skill that only runs inside one harness is a liability the day you switch tools or share it.

## The portability principle

Describe **capabilities and practices**, never harness mechanics. Say *what* to do ("search the codebase for callers", "run the tests and read the failures"), not *which named tool* does it ("use the Grep tool"). Every capable agent can read, edit, search, and run commands — name the action, and each harness maps it to its own tooling. If a sentence only makes sense inside one product, rewrite it.

## Find/replace: non-portable → portable

| Non-portable | Portable |
|---|---|
| "Use the Skill tool to invoke X" | "Apply the X playbook (`skills/X/SKILL.md`)" |
| "Use the Task tool / spawn a subagent" | "Delegate to a parallel worker if your environment supports it; otherwise do it sequentially" |
| "The Agent tool" | "A delegated worker / sub-task" |
| "Use Read/Edit/Grep to…" | "Read the file / edit the file / search the codebase for…" |
| `superpowers:X` / `anthropic-skills:X` / `plugin:X` | "the X playbook" (name skills with no plugin/namespace prefix) |
| "Produce `.docx` via the docx skill" | "Write the deliverable as Markdown; if document tooling is available (a docx skill, pandoc, python-docx), also export `.docx`" |
| "File a Beads/`bd` task" | "Record a follow-up in the project's task tracker (or a `TODO(owner)` in code)" |
| `great-cto:audit` / plugin machinery | "Run the project's audit checklist" — link the practice, not the plugin |
| `/some-slash-command` | "Run <the workflow it triggers> — in a harness with slash commands this may be exposed as `/x`" |
| `C:\Users\you\...` hardcoded paths | Relative paths from the repo root; describe skill-local files as "next to this playbook" |
| "Claude will… / Claude should…" | "The agent should…" or plain imperative: "Do X" |
| "your human partner said…" | "the user said…" — no persona lore |
| "Match the user's language (Russian, Uzbek, …)" | Belongs in the user's global rules file, not in a shared skill |

## Referencing other skills

Name the **practice** plus **where it lives**, never a harness invocation: "apply the debugging playbook (`skills/debugging`)" — not "call the debugging skill". An agent with a skill mechanism will load it; any other agent can open the path and read it.

For a **critical** dependency, always add a graceful-degrade line with a 2–3 line inline summary: "…if that playbook is unavailable, follow the core steps: reproduce → localize → fix root cause → add a regression test." Correctness must never depend on another skill being installed.

## Frontmatter contract

All major harnesses parse YAML frontmatter with `name` and `description`. Make it carry the routing load — a skill with no frontmatter is invisible to routing and undiscoverable elsewhere.

- `name` matches the directory, lowercase-kebab, no prefix.
- `description` states what the skill does **and** explicit trigger phrases ("Use when the user says X, Y, or asks to Z"). Describe *when to load it*, not a workflow summary. Keep it under ~500 characters — some loaders truncate long descriptions.
- Drop non-standard keys (`Tier`, `Category`, `version`, `tags`, `context`, `compatible_tools`): every harness ignores all but `name`/`description`, and they read as noise elsewhere.
- Lead the body with a **When to use / When not to use** section — the first thing a skimming agent reads.
- Keep the body under **~400 lines**; push detail to `references/` files loaded on demand. Never point at a `references/` file that does not exist.

## Parallelism that degrades gracefully

Phrase delegation as optional structure, not required mechanics: "These three analyses are independent — run them in parallel if your environment supports concurrent workers; otherwise execute them in order." The plan stays valid either way. Never make a correct result depend on concurrency or on a subagent mechanism existing.

## Bundled scripts and assets

If a skill ships scripts, say where they live relative to the playbook and give a no-script fallback: "Run the bundled `scripts/scan.py` next to this file; if it did not travel with the skill, perform the equivalent inline — `<the commands the script runs>`." Never assume a working directory or a global install path, and never vendor `node_modules` into the skill folder.

## Pre-commit checklist

1. Zero harness-specific tool names as proper nouns (Skill / Task / Agent / Read / Edit / Grep).
2. Zero plugin/namespace prefixes on skill references (`superpowers:` etc.), zero hardcoded absolute or OS-specific paths.
3. Cross-skill references use practice-plus-path form, with an inline fallback for anything correctness depends on.
4. Frontmatter has `name` + trigger-phrase `description`; body leads with when-to-use; under ~400 lines; every `references/` pointer resolves.
5. Parallel/delegated steps have an explicit sequential fallback.
6. Read-aloud test: every instruction is executable by a generic agent that can only read files, search, and run shell commands. Anything that fails the read-aloud test is harness lock-in — rewrite it.
