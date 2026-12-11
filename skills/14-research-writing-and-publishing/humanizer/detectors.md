# How AI detectors work, and their limits

Contents: 1 Detector types · 2 How scores are shown · 3 False positives · 4 What moves scores · 5 Data for re-calibration · 6 What to tell the user · 7 How each checker works (Turnitin, GPTZero, ZeroGPT, Originality, Copyleaks, Pangram)

## 1. Detector types
| Type | Signal | Examples | Strength / weakness |
|---|---|---|---|
| Token statistics (zero-shot) | How predictable each word is under a language model: perplexity, rank, entropy, curvature | GLTR, DetectGPT, Fast-DetectGPT, Binoculars, early GPTZero | No training needed. Small models work in-domain (GPT-2-small perplexity ≈0.91 AUROC on older GPT text), but on fresh Claude text it fell to 0.73 here; a small Binoculars pair reached 0.82 (`--deep` predictability view). Breaks under synonym swaps and editing (Binoculars on RAID: 79.6 → 43.5), and flags plain, predictable human writing. |
| Trained classifiers | A transformer fine-tuned on labelled human/AI text | Pangram, GPTZero 5, Turnitin, Originality, Copyleaks, open RoBERTa/DeBERTa checkpoints | The best commercial ones are trained on humanizer output too. Pangram's DAMAGE detector catches 98% of humanized text at 5% false positives. Open checkpoints generalise poorly to models newer than their training data. |
| Style features | Word lists, phrase templates, syntax, rhythm | this skill's `ai_check.py`, the Kaggle LLM-detect solutions | Fast, explainable, no model download. About 0.99 AUROC in-domain but 0.86–0.90 across domains. A screening signal, not a verdict. |

- **TMR** (`scripts/deep_check.mjs`): a RoBERTa-base classifier, AUROC 0.993 on the RAID leaderboard, MIT licence, 126 MB quantized ONNX.
  - It caught 55 of 72 fresh Claude texts (the pattern scorer caught 38), but it also flagged 85 of 260 human texts (33%). It flags casual writing most: 14/20 reddit posts, 12/20 debate posts, 11/20 wikihow guides, 10/20 peer reviews and 8/20 student essays, against 0–3 of 20 for news, books and abstracts, the genres it was trained on.
  - The two scorers fail on different genres: the pattern scorer over-flags formal academic text, TMR over-flags casual text. When both say AI, only 8 of 260 human texts (3%) were flagged, and 31 of 72 Claude texts were still caught. At a 5% false-positive rate, their average caught 57% of the Claude texts, against 29–33% for either one alone (AUROC 0.86 vs 0.80–0.82). This is why `ai_check.py --deep` reports one combined verdict.
  - The price is many "unclear" verdicts: the two disagreed on 101 of 260 human texts (39%) and 32 of 72 Claude texts. Both said human for 151 of 260 human texts (58%).
  - Caveat: a small sample, and some of the human texts may be in each model's training data. Re-measure after any model change (`evals/README.md`).
  - It reads paragraph breaks as an AI signal: the same words scored 98% with "\n\n" between paragraphs and 1% without. `deep_check` collapses whitespace before scoring for this reason.
  - It is unstable near the middle: deleting one "the" moved a rewrite from 31% to 6%. Read it as low (under 30), high (over 70) or unclear, not as an exact number.
  - Some genres stay high whatever the wording: apology and service emails, step-by-step listicles and reason-by-reason explainers stayed at 80–99% after good rewrites in this skill's tests.
- **GPTZero (2026)**: a deep classifier with a document head and a sentence head trained together. Classes are Human / AI / Mixed, with AI split into pure, polished or paraphrased. Perplexity and burstiness are now only "indicators".
- **Turnitin**: scores overlapping windows of 5–10 sentences and needs at least 300 words. It hides scores from 1–19% because they are unreliable. It added "AI bypasser" (humanizer) detection in August 2025; no independent accuracy figures exist.
- **Pangram**: trained with hard negatives and humanizer output. It was the only detector under a 0.5% false-positive cap in a 2025 University of Chicago (Booth) audit.

## 2. How scores are shown (why two numbers)
- GPTZero's headline percentage is the model's *confidence in its class for the whole document*, not the share of sentences that are AI. A "70% AI" result does not mean 70% of the text is AI.
- This skill reports both, separately:
  - **AI likelihood**: a calibrated document probability.
  - **AI-like share**: the share of words in flagged sentences. A sentence is flagged only when it scores 50% or more and carries at least one named tell, so every flag comes with a reason. Modern AI text can have a high likelihood with a low share: the signal is spread across the document (rhythm, word choice) rather than sitting in particular sentences.
- Below about 100 words no detector is reliable. GPTZero's false-positive rate is 0.116% at 50–99 words and under 0.001% at 500+ words. Ghostbuster is unreliable at 100 tokens or fewer.

## 3. False positives
- **Non-native English writers**: in 2023, detectors averaged a 61% false-positive rate on TOEFL essays, because simpler vocabulary looks predictable (Liang et al.). In Pangram's 2026 test, zero-shot detectors still flagged 56–67% of non-native text. Well-trained classifiers report near 0%.
- **Formal, technical and template-like writing**: abstracts, legal text, lab reports and heavily edited prose read as predictable and uniform.
- **Text that leans on AI-favoured words** because the writer reads a lot of AI text. Human vocabulary is drifting toward these words too (podcasts and talks since 2023).
- **Model turnover**: one detector caught over 99% of a vendor's rewrites just before a new model generation, and 3.8% just after.
- A user who says "I wrote this myself and it was flagged" is often right. Explain which signals fired, show the edits that would lower them, and say that no detector result is proof.

## 4. What moves scores
- Paraphrasing defeated 2023 detectors. DIPPER cut DetectGPT from 70.3% to 4.6% at 1% FPR. Detectors trained on paraphrased and humanized text have since largely recovered.
- Character tricks (homoglyphs, zero-width characters, odd spaces) and deliberate misspellings fool some weak detectors. Modern ones flag them as tampering. The script warns about them.
- Thesaurus synonym swaps produce "tortured phrases", which Pangram flags as a humanizer signature.
- Telling a model to "write like a human" is the weakest approach. An o1-Pro rewrite guided by a list of AI tells beat GPTZero, with only 46.7% still caught, but not Pangram (90%) or expert readers (100%).
- What changes how text reads, to people and detectors alike, is structural editing:
  - templates
  - "-ing" clauses
  - nominalisations
  - rhythm
  - specificity
  - register
  - matching real human samples (style similarity rose from 0.71 to 0.83 with exemplars)
  
  Even then, a classifier trained on humanizer output can still catch the text. Nothing guarantees a pass.

## 5. Data for re-calibration
- **COLING 2025 MGT** (English): human vs GPT-4o, GPT-4, Llama 3 and others across ten genres, including reddit, wikihow, student essays and reviews. It is the default source of `scripts/fetch_data.py` and supplies the casual human writing that RAID lacks. Without it the scorer learned that contractions mean AI.
- **RAID** (`liamdugan/raid`, Dugan et al. 2024): human vs 11 generators, 8 domains, 11 attacks. The datasets-server search index is partial, so only abstracts, books, news and poetry are reachable. `fetch_data.py --source raid` samples it with attack = none.
- Avoid MAGE unless you flip its labels: it uses 1 = human.
- Add fresh samples from current models: ask a current model for ordinary pieces in several genres (essays, blog posts, emails, reviews, posts) and label them `1`.
- Add human text in the genres users actually check (student essays, personal posts). Use pre-2023 text so it is not contaminated by AI.
- Keep a held-out split. Pick the 50% / 85% cut-offs so that false positives on human text stay low: `train.py` prints FPR@0.5 and FPR@0.85.

## 6. What to tell the user (one or two lines, not a lecture)
- "This is an estimate from writing patterns, not proof. Other detectors use different methods and may disagree."
- For humanize: "This makes the text read naturally and removes AI patterns. No tool can guarantee a particular detector's verdict."
- If the text is for a course or institution that requires the person's own writing, mention once that its policy applies. Do not moralise or refuse.

## 7. How each checker works, and the `--deep` view that imitates it
None of these vendors publishes its model. Below is what each one documents, plus independent tests. The `--deep` views rebuild the *method* with small open models, not the product, so their numbers will not match the real tools; they show which kind of checker a text would trouble.

| Checker | How it decides | What its % means | Independent evidence | Closest view |
|---|---|---|---|---|
| Turnitin | A trained transformer. The text is cut into overlapping segments of a few hundred words (about 5-10 sentences); each sentence is scored in the context of the segments around it and the scores are pooled. Only prose sentences count: bullet lists, tables, headings, code and poetry are skipped. It needs 300+ words of prose. Since August 2025 a second detector marks text run through humanizers ("AI bypassers"), English only. In 2026 its ensemble became a single model. | The share of qualifying prose predicted AI. 1-19% is shown as "*" because it is unreliable. Highlights are split into AI-generated and AI-paraphrased. | Vendor figures only: under 1% false positives for documents shown at 20%+, about 4% of human sentences misflagged, more often at the start and end of a document. No independent test of the bypasser detector. | Turnitin-style windows |
| GPTZero | Began as perplexity + burstiness under a language model. Since 2024 it is a supervised deep classifier with a document head and a sentence head (Human / AI / Mixed; AI split into pure, polished and paraphrased). Perplexity and burstiness are now shown only as indicators. | Confidence in the class for the whole document, not the share of AI sentences. | UChicago 2025: under 1% false positives and 0-2% of AI text missed, but it "largely loses its capacity" on humanized text. | Trained classifier, plus the sentence flags |
| ZeroGPT | Proprietary ("DeepAnalyse"). Vendor and reviewers describe predictability (perplexity), burstiness and classifier features. | A % with highlighted sentences. | RAID: it could not get below 16.9% false positives at any threshold. It was among the tools that flagged most non-native essays in 2023. | Predictability |
| Originality.ai | Proprietary trained classifier ("5.0" models since 2026). | Confidence that the text is AI rather than original. | RAID: 85% caught, but 9% once look-alike letters were swapped in. UChicago: missed 10-40% of AI text depending on the generator. | Trained classifier |
| Copyleaks | Proprietary classifier. "AI Logic" points at phrases it links to AI. | A % with highlighted phrases. | Vendor: 0.2% false positives from a 100-text study. A competitor's test found about 1 in 20 human documents flagged. | Trained classifier + pattern scorer (phrases) |
| Pangram | A trained transformer with hard-negative mining (an AI "mirror" text for each human false positive) and humanizer output in training. EditLens estimates how much AI editing a text has had. | A class plus an edit level (light, moderate, heavy, fully AI). | The only tool under 0.5% false positives in the 2025 UChicago audit. Vendor: 98% of humanized text caught at 5% false positives. | None: no open model is trained this way |

- **Why one text gets different numbers.** The tools belong to different families (a trained classifier vs a predictability score), report different units (a share of the text vs a confidence), use different minimum lengths and cut-offs, and were trained on different data. 60% on one tool and 3% on another is ordinary, not a contradiction.
- **Predictability tools flag what is predictable.** Formal academic prose, template genres (case analyses, lab reports, literature summaries) and non-native writing all read as predictable to a language model. A formal paper that the pattern scorer and the classifier call human can still score high on ZeroGPT. Fixing that means adding the writer's own specifics (an example, a number, a judgement) rather than swapping words; word swaps raise perplexity but read worse and trip humanizer detectors.
- **Turnitin counts prose only.** A text that is mostly lists, tables and headings may get no score; the same content as paragraphs gets one.
- **Limits of the views.** The Turnitin-style windows run TMR, so they inherit its over-flagging of casual writing (§1). The predictability view uses Binoculars with a 135M-parameter pair (SmolLM2 base + instruct), far smaller than the 7B pair it was published with. Plain perplexity from GPT-2 was tested first and rejected: it separated fresh Claude text from human text far worse (AUROC 0.73 vs 0.82), because modern models write less predictably than older GPT models did. Burstiness separated almost nothing (AUROC about 0.57), so it is printed as an indicator only, as GPTZero now does (measured numbers: `evals/README.md` §7).
