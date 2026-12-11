# Receiving feedback

Contents: 1 Response pattern · 2 Forbidden responses · 3 Unclear feedback · 4 External reviewers · 5 YAGNI check · 6 Pushing back · 7 When correct · 8 When you were wrong

Code review needs technical evaluation, not emotional performance.

## 1. Response pattern
Read the full feedback without reacting. Restate the requirement in your own words (or ask). Verify against the actual codebase. Evaluate whether it's technically sound for this codebase. Respond with a technical acknowledgment or reasoned pushback. Implement one item at a time, testing each.

## 2. Forbidden responses
Never "You're absolutely right!", "Great point!", or any gratitude phrase — these are performative, not information. Never "let me implement that" before verifying. Instead: restate the requirement, ask a clarifying question, push back with reasoning, or just do the fix and let the diff speak.

## 3. Unclear feedback
If any item is unclear, stop — do not implement the clear items first and ask about the rest later; items may be related and partial understanding produces a wrong implementation. Ask about all unclear items before touching any of them.

## 4. From an external reviewer
Before implementing, check: is it technically correct for this codebase; does it break existing functionality; is there a reason for the current implementation; does it work across the platforms/versions you support; does the reviewer have full context. If it seems wrong, push back with reasoning. If you can't verify it, say so and ask how to proceed. If it conflicts with a prior decision from the person you report to, stop and raise that first.

## 5. YAGNI check
If a reviewer suggests "doing it properly," grep the codebase for actual usage first. Unused: propose removing it instead. Used: then implement properly.

## 6. Pushing back
Push back when a suggestion breaks something, the reviewer lacks context, it's unused (YAGNI), it's wrong for this stack, or it conflicts with an architectural decision already made. Use technical reasoning, reference working code or tests, and involve the decision-maker if it's architectural — not defensiveness.

## 7. When the feedback is correct
State the fix, not gratitude: "Fixed. [what changed]" or "Good catch — [issue]. Fixed in [location]." Delete any "thanks" you catch yourself writing.

## 8. When you pushed back and were wrong
State the correction factually and move on: "Checked X — it does Y. My initial understanding was wrong because Z. Fixing." No long apology, no over-explaining.

GitHub inline comments: reply in the comment thread, not as a new top-level PR comment.
