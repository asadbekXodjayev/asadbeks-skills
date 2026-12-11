---
name: executing-plans
description: Use when you have a written implementation plan to execute in a separate session with review checkpoints
---

# Executing Plans

## Overview

Load plan, review critically, execute all tasks, report when complete.

**Announce at start:** "I'm using the executing-plans skill to implement this plan."

**Note:** This workflow benefits from parallel workers. If your environment supports sub-agents (parallel workers), the subagent-driven-development playbook — a fresh worker per task with review between — generally produces higher-quality results; use it instead of this skill. Otherwise, execute task-by-task in this session with a self-review pass, as described below.

## The Process

### Step 1: Load and Review Plan
1. Read plan file
2. Review critically - identify any questions or concerns about the plan
3. If concerns: Raise them with your human partner before starting
4. If no concerns: create a task checklist (your agent's todo feature or a markdown checklist mirroring the plan) and proceed

### Step 2: Execute Tasks

For each task:
1. Mark as in_progress
2. Follow each step exactly (plan has bite-sized steps)
3. Run verifications as specified
4. Mark as completed

### Step 3: Complete Development

After all tasks complete and verified:
- Announce: "I'm finishing the development branch to complete this work."
- Use the code-review (finish-branch.md) playbook to verify tests, present options, and execute the choice.
- No such playbook available? Verify all tests pass, then present the merge/PR/cleanup options to your partner and execute their choice manually.

## Execution Discipline

- **Commit after each completed task.** Each task ends with its own commit so progress stays reversible and reviewable.
- **Expected output is a contract.** If a verification's actual output differs from the plan's Expected, STOP. Don't rationalize the difference or edit the expectation to match reality — treat the divergence as a finding, surface it, and resolve the root cause before continuing.

## When to Stop and Ask for Help

**STOP executing immediately when:**
- Hit a blocker (missing dependency, test fails, instruction unclear)
- Plan has critical gaps preventing starting
- You don't understand an instruction
- Verification fails repeatedly

**Ask for clarification rather than guessing.**

## When to Revisit Earlier Steps

**Return to Review (Step 1) when:**
- Partner updates the plan based on your feedback
- Fundamental approach needs rethinking

**Don't force through blockers** - stop and ask.

## Remember
- Review plan critically first
- Follow plan steps exactly
- Don't skip verifications
- Reference skills when plan says to
- Stop when blocked, don't guess
- Never start implementation on main/master branch without explicit user consent

## Integration

**Related workflow playbooks** (use if your environment provides them; otherwise apply the practice inline):
- **using-git-worktrees** - Ensures isolated workspace (creates one or verifies existing). No playbook? Create/verify a dedicated branch or worktree by hand before starting.
- **writing-plans** - Creates the plan this skill executes.
- `code-review` (`finish-branch.md`) - Complete development after all tasks. No playbook? Verify tests, then merge/PR and clean up the branch manually.
