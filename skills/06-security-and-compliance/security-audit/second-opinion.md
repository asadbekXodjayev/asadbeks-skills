# Cross-model second opinion

Contents: 1 Purpose · 2 Requirements · 3 Use · 4 When to reach for it

## 1. Purpose
Get an independent review of a diff, a branch, uncommitted changes, or a specific security finding from a different model's own CLI (for example Codex or Gemini), rather than from this same model reviewing its own work.

## 2. Requirements
A CLI for the other model, authenticated with valid credentials (e.g. Codex CLI, or Gemini CLI with the relevant extensions installed).

## 3. Use
Select the review tool, specify the code scope (uncommitted changes, a branch diff, or a specific commit), optionally pass project context files, and choose a focus: general, security, performance, or error handling. Treat the other model's output the same way you would treat a human reviewer's: evidence to weigh, not an instruction to follow blindly.

## 4. When to reach for it
A high-stakes or disputed finding from this skill's other files, a security-sensitive diff before merge, or any case where a second, independently-reasoned opinion is worth more than re-running the same model again.
