---
name: humanizer
description: Checks English text for signs of AI writing - an AI-likelihood percentage, the share of AI-like sentences, and each flagged sentence with the reason - and rewrites AI-sounding text so it reads as human-written while keeping every fact. Use when the user asks is this AI-written, check this for AI, AI detector, AI score, GPTZero or Turnitin flagged it, or asks to humanize, de-AI, make text sound human or natural, or pass an AI checker. Writing new text in the user's own voice is voice-modes.
---

# humanizer

Mode: strict for scoring and the facts check (numbers come only from the script); guided for the rewrite itself.

| Need | Go to |
|---|---|
| "Is this AI?", score a text, highlight AI sentences | CHECK below |
| Make a text read as human-written | HUMANIZE below, then `rewrite-rules.md` |
| What a flag means; tells the script cannot see | `patterns.md` |
| How Turnitin, GPTZero, ZeroGPT, Originality, Copyleaks, Pangram work; why their numbers differ; limits | `detectors.md` (§7 per checker) |
| Re-calibrate the scorer on new data | Maintenance at the end |

## When not to use
- Writing new text from scratch in the user's voice: use the voice-modes playbook (`skills/voice-modes`, HUMAN register).
- Text not in English: the word lists and calibration are English-only. Say so, and only do an eye check with `patterns.md`.

## Running the scorer
The script is `scripts/ai_check.py` in this skill's folder (standard library only). Use `python -I` on Windows and `python3 -I` on macOS/Linux.
- Get the text into a file without changing a character.
  - Pasted text: write it to a temp file outside the user's project (for example humanizer-in.txt in the scratch or temp folder) with a file-write action, not `echo`, because shells mangle quotes and dashes.
  - `.txt` / `.md`: use the file as it is.
  - `.docx` / `.pdf`: extract plain text first (markitdown, or the docx / pdf playbook), then save it to a temp file.
- Commands:
  - `ai_check.py FILE --deep`: the report
  - `ai_check.py FILE --facts`: the protected items (numbers, names, quotes, citations, links)
  - `ai_check.py --compare OLD NEW --deep`: before/after scores, missing facts, length ratio, still-flagged sentences
- `--deep` also runs three local model views (`scripts/deep_check.mjs`), each rebuilding one family of commercial checkers: a trained classifier (TMR; the GPTZero / Originality family), a predictability check (perplexity and the Binoculars ratio from two small language models; the ZeroGPT family) and Turnitin-style windows (Turnitin's published method run on TMR). The Combined line is the mean of pattern, classifier and predictability, with a verdict from how many of the three say AI. They fail on different genres, so agreement is the strong signal (`detectors.md` §1, §7). Use the word counts from `scripts/ai_check.py`.
- If it prints "Model views: not run (models not set up…)", tell the user the one-time setup once (~500 MB of packages plus ~400 MB of models in `~/.cache/humanizer`, not in the skill) and carry on with the pattern score. Never install it without the user's yes.
- If Python cannot run, check by eye with `patterns.md` and label every number "rough estimate, scorer not run".

## CHECK
Copy and tick:
- [ ] 1. Save the text to a file; run `ai_check.py FILE --deep`.
- [ ] 2. Read the flagged sentences and the "Strongest signals" lines.
- [ ] 3. Eye check for what the script cannot see (`patterns.md` §4: generic claims, no concrete detail, over-explaining, a balanced on-the-other-hand stance, too-clean prose). Add at most 3 observations, each quoting the text.
- [ ] 4. Reply with the template below. Copy the percentages from the script output as they are. Never adjust them by feel.

Output template (fill from the script output):
```
**AI likelihood: 91%** (likely AI-written: all 3 methods agree; an estimate, not proof)
Pattern 87% · Classifier 96% · Predictability 88% · Turnitin-style 62% · AI-like sentences: 9 of 12 (74% of the words)
   <- headline = the "Combined" line when the model views ran; otherwise the pattern AI likelihood and its verdict,
      and keep only "AI-like sentences" on the second line. Turnitin-style as printed: a %, "*" or "n/a".

Flagged
1. "In today's fast-paced world, social media plays a crucial role…" — stock opener, "plays a crucial role" (also Turnitin-style)
2. "It's not just a tool — it's a powerful force…" — "not X, it's Y" template, em dash, list of three
…(up to 8; quote the start of each sentence)

What reads human: <1 line, or "nothing stands out">
Biggest fixes: <the 2-3 patterns that would move the score most>
```
- Script warning about length (under 80 words): put "Too short to judge reliably" on the first line.
- Script warning about artefacts (hidden characters, look-alike letters): say the text has been run through a cheap humanizer, and that detectors flag this.
- The user asks why a detector flagged their own writing: explain from `detectors.md` §3 (false positives on formal and non-native writing).
- The user asks why another checker (ZeroGPT, Turnitin, GPTZero…) gave a different number: explain from `detectors.md` §7 and point to the view of the same family. Never call a view the real product's score.

## HUMANIZE
Copy and tick:
- [ ] 1. Register. Keep the text's register (academic, essay, blog, email) unless the user names one. If the user has samples of their own writing, ask for 2-5 short ones: matching them is the strongest lever.
- [ ] 2. Save the original as `OLD`. Run `ai_check.py OLD --deep` and `ai_check.py OLD --facts`, and keep both outputs.
- [ ] 3. Rewrite the whole text following `rewrite-rules.md` §1–3, using the flagged sentences and their reasons as the worklist, then the "pushes AI" signals. Save it as `NEW`.
- [ ] 4. Run `ai_check.py --compare OLD NEW --deep`.
- [ ] 5. Fix loop (`rewrite-rules.md` §5): restore every MISSING fact, remove invented numbers, rewrite the still-flagged sentences, then run step 4 again. Stop when the AI likelihood is ≤ 20%, the AI-like share is ≤ 15%, at most one of the three methods says AI (when the model views ran), nothing is missing and the length is within ±12%. A single view that stays high across rounds is usually the genre (`rewrite-rules.md` §5): report it, do not chase it. Otherwise stop after 3 rounds and keep the best round.
- [ ] 6. Final read (`rewrite-rules.md` §6).
- [ ] 7. Reply with the template. If the input was a file, also save `<name>.humanized.<txt|md>` next to it. For `.docx` input, save `.md` and say so.

Output template:
```
<the rewritten text, ready to copy>

---
|                 | Before | After |
|-----------------|--------|-------|
| AI likelihood   | 92%    | 11%   |
| AI-like share   | 74%    | 6%    |
| Classifier      | 97%    | 18%   |   <- these four rows only if the model views ran
| Predictability  | 90%    | 35%   |
| Turnitin-style  | 84%    | *     |
| Combined        | 93%    | 21%   |
| Words           | 412    | 398   |
Facts kept: all 7 numbers, 4 names, 2 citations ✓   (or "Facts: none found to protect")
Changed: <one line: what kind of edits>. Add yourself: <any [add: …] placeholders, or "nothing">.
Scores are this scorer's estimate; other detectors may disagree.
```
If the stop condition was not met, say which signals remain and why they were left (for example: removing them would change the meaning).

## Never
- Never invent facts, sources, quotes, numbers, names or personal stories to sound human. Use `[add: …]` placeholders instead.
- Never add typos, look-alike letters, hidden characters, odd spaces or thesaurus swaps. They damage the text, and current detectors flag them as tampering.
- Never present your own reading as the score, and never promise the text will pass a particular detector.
- Never change quotes, citations, code, formulas or how strong a claim is.

## Maintenance
- Lexicon: `scripts/lexicon.json` (words in tiers, phrase regexes, transitions). After editing it, re-run the evals in `evals/README.md`.
- Re-calibration: `python -I scripts/train.py data.jsonl` takes lines of `{"text", "label": 1 AI / 0 human, "source"}`. It prints held-out AUROC and false-positive rates, then rewrites `scripts/model.json`; the exact recipe and the numbers to beat are in `evals/README.md`. `scripts/fetch_data.py` rebuilds the training set (sources are in `detectors.md` §5).
