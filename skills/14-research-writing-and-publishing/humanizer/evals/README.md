# Evals: how to check the scorer and the humanizer still work

Contents: 1 Files · 2 Quick checks · 3 Detection · 4 Humanizer · 5 Re-training · 6 Model history · 7 Model views (`--deep`)

Run everything with `python -I` (`python3 -I` on macOS/Linux) from the skill folder. The datasets named below live outside the skill. Rebuild them with `scripts/fetch_data.py`, plus fresh text you generate from current models (`detectors.md` §5).

## 1. Files
| File | What it is |
|---|---|
| `sample_ai.txt`, `sample_human.txt`, `tamper.txt` | smoke tests: obvious AI text, a human paragraph, text with hidden characters and look-alike letters |
| `run_eval.py DATA.jsonl [--model PATH] [--depth N]` | scores a labelled JSONL (`{"text","label","source"}`), prints AUROC and accuracy by source |
| `humanize_eval.py DIR [--tmr \| --deep] [--json]` | before/after table for every `ID.orig.txt` + `ID.new.txt` pair; exits 1 if any text fails the stop condition |
| `fit_lm.py prepare / fit` | calibrates the predictability view (`scripts/lm_model.json`) from features dumped by `deep_check.mjs --calibrate` (§7) |
| `training_report.txt` | the full output of the training run that produced the live `scripts/model.json` |

## 2. Quick checks (after any edit to `ai_check.py` or `lexicon.json`)
- `scripts/ai_check.py evals/sample_ai.txt --deep` should say very likely AI, with both methods agreeing (100% pattern, 99% model in the last run).
- `scripts/ai_check.py evals/sample_human.txt --deep` should say very likely human, with both methods agreeing (4% pattern, 1% model).
- `scripts/ai_check.py evals/tamper.txt` must print the tampering warning.
- Every flagged sentence must have a "why" line. A flag without a reason is a bug: flags need a named tell whose weight pushes AI.

## 3. Detection (live model v4c, 2026-12)
Internal test split: 941 documents, COLING 2025 + RAID + fresh Claude. Test AUROC is 0.910.

| Cut-off | Human text flagged | AI text caught |
|---|---|---|
| 35% | 23.6% | 88.4% |
| 50% | 13.5% | 82.0% |
| 65% | 8.0% | 73.7% |
| 85% | 2.7% | 60.2% |

The harder test uses 72 held-out fresh Claude texts (Haiku, Sonnet and Opus; essays, blogs, emails, news, fiction and more) against 260 human texts (20 per genre, 13 genres, cut to 350 words).

| Method | AUROC | Claude caught at ≥50% | Human flagged at ≥50% | Caught at 5% FPR |
|---|---|---|---|---|
| pattern scorer (`ai_check.py`) | 0.816 | 39/72 | 32/260 | 29% |
| TMR transformer (`deep_check.mjs`) | 0.804 | 55/72 | 85/260 | 33% |
| combined, the mean of the two (`--deep`) | 0.863 | 56/72 | 48/260 | 57% |

- Both say AI: 31/72 Claude, 8/260 human. Both say human: 9/72 Claude, 151/260 human. Split, reported as "unclear": 32/72 Claude, 101/260 human.
- TMR's false positives are in casual genres: reddit 14/20, debate posts (cmv) 12/20, wikihow 11/20, peer reviews 10/20, student essays 8/20. The pattern scorer's are in formal genres: arxiv 7/20, abstracts 6/20.
- Weak spots for the pattern scorer: Claude fiction and reddit-style posts.
- Caveat: some human texts may be in each model's training data (COLING for the pattern model, RAID for TMR), so the real error rates are likely a little higher.

## 4. Humanizer (12 held-out AI texts, 2026-12)
Texts t01–t12 (Claude essays, an email, news, an explainer, a blog post, an abstract, a review, and three GPT-4/4o texts from COLING) were humanized by agents following SKILL.md, one model per set of four. They are scored here with the live model:

| | Before | After |
|---|---|---|
| Pattern AI likelihood (mean) | 83% | 36% |
| AI-like share (mean) | 38% | 9% |
| TMR model score (mean) | 90% | 44% |
| TMR under 50% | 1/12 | 7/12 |
| Combined verdict "both say human" | 0/12 | 5/12 |
| Facts intact | | 12/12 |

- By model: Opus met or nearly met every target on 3 of 4 texts. Sonnet did so on 2 of 4, and Haiku was weakest. After the rule fixes from that run (§1.5 structure and headings, §2.4 average sentence length, §5.4 document-level signals), a Haiku re-run on its four hardest texts dropped the pattern score from a mean of 85% to 43% (t06 27%, t09 17%, t10 46%, t12 82%).
- Texts that stay high: TMR does not move on apology emails (t04: 98%), reviews (t09: 92–98%), numbered how-to lists (t12: 91–99%) or reason-by-reason explainers (t11: 82%), even after good rewrites. Do not chase it (`rewrite-rules.md` §5).
- The TMR score is unstable near the middle: deleting one "the" moved t08 from 31% to 6%.
- The texts are in `Desktop/grain/research/humanize_eval/` and `humanize_eval_v2/`. Re-run with `python -I evals/humanize_eval.py DIR --tmr`.

## 5. Re-training
Recipe for the live model (v4c):
```
python -I scripts/train.py coling.jsonl raid.jsonl claude_train_a.jsonl claude_train_b.jsonl claude_train_c.jsonl \
    --upweight claude-train=5 --drop sent_len_mean --out model_candidate.json > report.txt
```
- `claude_train_*`: 90 fresh Claude texts kept separate from the 72 held-out ones. `--upweight` repeats them 5 times because they are the only current-model text in the set.
- `--drop sent_len_mean`: average sentence length points different ways in different genres, so as one weight it only encoded genre. Left in, it punished rewrites made of short sentences.
- `SIGNS` in `train.py` fixes the direction of features where the literature and the per-genre data agree. Check that every weight in the new model respects it.
- Accept a candidate only if:
  - test AUROC is at least 0.905;
  - human flagged at the 85% cut is at most 3.5%;
  - held-out Claude caught at ≥50% is at least 37/72;
  - the §2 quick checks still pass.
  Only then copy it over `scripts/model.json`, and copy `report.txt` to `evals/training_report.txt`.
- Keep the previous model file so you can roll back.

## 6. Model history
- **v3**: unconstrained. It learned that short sentences, contractions and first person mean AI, mostly through correlated features and the first-person prompts used for the fresh Claude samples. As a result it punished rewrites that followed the rules.
- **v4c**: weights with fixed signs; features clamped at the 1st/99th percentile on both sides; no average sentence length. Lists of three now also catch triads that repeat the same opening word. Test AUROC is the same as v3 (0.910 vs 0.912). After the switch, a sentence is flagged only if it carries a named tell that pushes AI.
