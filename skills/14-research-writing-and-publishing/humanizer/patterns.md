# AI-writing patterns

Contents: 1 Vocabulary · 2 Phrase templates · 3 Syntax · 4 Tells the script cannot see · 5 Human signals · 6 Model and era drift · 7 Weak signs

These are signs, not proof. Humans use every one of them sometimes. A text is suspect when many of them pile up, especially the structural ones. The script's lists live in `scripts/lexicon.json`. This file explains them and adds the tells that need a reader.

## 1. Vocabulary
- Strongest single words, measured as excess frequency in 2024 abstracts against the pre-2023 trend (Kobak et al. 2025):
  - delves ×28, underscores ×14, showcasing ×11, meticulously ×10, delve ×8, intricacies ×8, intricate ×7, surpassing ×7, commendable ×7, garnered ×5, realm ×5, groundbreaking ×5, encompassing ×4
  - ×2.5–4: pivotal, multifaceted, transformative, seamlessly, nuanced, fostering, leveraging, adept, dependable
- GPT-4o against human writing on matched prompts (Reinhart et al. 2025): camaraderie ×162, tapestry ×155, intricate ×119. Llama 3: unease ×101.
- Frequent words that inflate scores in bulk: additionally, crucial, insights, comprehensive, notable, enhance, potential.
- Word lists built from GPT output barely catch Claude text (near chance on Claude essays; Schmalz & Tack 2025). On current models, trust structure (§2–3) more than words.
- Not a tell, whatever folk wisdom says: "moreover" fell in 2024 abstracts, and GPT-4 essays use *fewer* discourse markers than students (Herbold 2023). Transition words alone are weak evidence.

## 2. Phrase templates
Phrases are far more telling than single words: ×50–×900 against human text, versus ×2–×28 for single words (GPTZero lists, via Schmalz & Tack 2025).

| Family | Examples (×N vs human where measured) | Fix |
|---|---|---|
| Inflated significance | "plays a crucial role in shaping" ×155–250, "left an indelible mark" ×319, "a rich tapestry" ×227, "stands as a testament", "marks a pivotal moment", "enduring legacy" ×84 | delete the clause or state the plain fact |
| Insight filler | "provided valuable insights" ×902, "gain a deeper understanding" ×131, "sheds light on" ×130, "the complex interplay" ×89, "adds a layer of complexity" ×194 | say what was actually found |
| Negative parallelism | "It's not X, it's Y" (up to ×6.3), "not just X, but Y", "no X, no Y, just Z", "is not simply X" | a direct claim about Y |
| Trailing "-ing" commentary | ", highlighting the importance of…", ", underscoring…", ", fostering…", ", reflecting a broader…" | cut, or make it a full sentence with a subject |
| Copula avoidance | "serves as", "stands as", "boasts", "functions as" | is / has |
| Vague attribution | "experts argue", "studies show", "industry reports" | name the source or drop it |
| Openers | "In today's fast-paced world" ×107, "In the realm of", "Let's dive in" | start with the point |
| Closers | "In conclusion", "Despite these challenges", "looking ahead", "the future is bright", "Ultimately, the key lies in" | end on the last real point |
| Chatbot residue | "Certainly!", "Here's a…", "I hope this helps", "Let me know if…", "You're absolutely right", "As an AI…", `[Your Name]`, `oaicite`, `utm_source=chatgpt.com` | delete |
| Fiction clichés | "voice barely above a whisper", "eyes never leaving", "air thick with", "couldn't shake the feeling", "heart pounding in her chest" | concrete action |

## 3. Syntax
Measured on GPT-4o against humans on matched prompts (Reinhart et al., PNAS 2025). Base models match human rates, so these habits come from chat tuning.
- Present participial clauses ×5.3. The script counts trailing ", -ing" clauses and sentence-initial "-ing" openers ("Leveraging X, the team…").
- Nominalisations ×2.1 ("the implementation of", "an improvement in"). The script tracks the `nominal` rate.
- That-clauses as subjects ×2.6; phrasal coordination ("X and Y" noun pairs) ×1.9.
- Agentless passives at about ×0.5: AI uses *fewer*. Fewer modals and fewer "I think"/"probably" stance markers (Herbold 2023: modals 10.8 per essay for humans vs 6.1 for GPT-4; epistemic markers 0.06 vs 0.00).
- Sentence length: AI clusters at 15–25 words with low variance. People scatter: fragments next to 40-word sentences. Burstiness is the coefficient of variation of sentence length (`sent_len_cv`).
- AI documents also tend to come out shorter than a human's answer to the same prompt, with uniform paragraphs.

## 4. Tells the script cannot see
Check these by eye in CHECK step 3. Quote the text when you mention one.
- **Regression to the mean**: specific facts swapped for generic, important-sounding claims, so nothing in the text could only have been written by this author.
- **No concrete detail**: no names, places, dates, numbers, sensory details or personal stakes, and examples that could appear in any essay on the topic.
- **Balanced both-sides stance with no position** ("On one hand… on the other…", "a double-edged sword").
- **Over-explaining**: defining the obvious, restating the question, ending each paragraph with a one-line moral.
- **Too-clean prose**: perfectly uniform register, no idiom or aside, every paragraph the same shape (topic sentence, three points, wrap-up).
- **Lists of three everywhere**: adjectives, examples and clauses always in threes.
- **Elegant variation** (older models): cycling synonyms for the same noun ("the city… the metropolis… the urban centre").
- **Stock names and titles**: "Sarah" or "Emily" in examples (63–70% of GPT-4o and Claude articles), unneeded "Dr."/"Prof.", and "notes" or "explains" where a person would write "says".
- **Formatting residue**: bold lead-ins on bullets, title-case headings, emoji bullets, "---" dividers, and markdown in a plain-text medium.

## 5. Human signals (push the score down)
Contractions in informal text; first-person stance ("I think", "probably"); questions and asides in brackets; genuinely short and genuinely long sentences side by side; specific names, numbers and places; negative emotion (fear, annoyance, disgust: LLM text skews positive); modal verbs; mild redundancy and repetition of the same word instead of synonyms; informal words in a casual register. Typos are not a reliable human signal, and adding them is banned (`rewrite-rules.md` §4).

## 6. Model and era drift
- **Fading or historical**: "delve" (peaked 2023–early 2024), "As an AI language model", knowledge-cutoff lines, "In conclusion" summaries, heavy promotional tone. Em dashes were the top tell for GPT-4o and Claude up to Opus 5, but have been suppressed since GPT-5.1, Claude Opus 5.5 (−99%) and Gemini 3.1.
- **Persistent across generations**: negative parallelism, trailing "-ing" commentary, inflated significance, lists of three, uniform sentence length, summary or moral closers.
- **Newer (2026) tells**:
  - Claude: "this matters" / "why X matters" (×116 / ×92), "looking ahead", "dependable", "is especially helpful", "can help you"
  - GPT-5.6/6: "does not (by itself) establish", "should be treated as… rather than…", "not necessarily", "is not simply X", "may/can provide"
  - Source: Graphite 2026, via press coverage, so lower confidence.
- **Suppressing one tell creates another.** Dash-free 2026 models lean on commas and full stops, giving sentences of 8–20 words. A long text with no dashes at all, and a uniform comma-heavy rhythm, is a weak 2026 sign. So a humanizer should vary punctuation, not just delete dashes.

## 7. Weak signs (do not lean on them alone)
Perfect grammar; formal register (non-native and academic writers get false positives here); transition words alone; curly quotes (word processors add them); a single em dash; one "crucial". Wikipedia's AI-cleanup editors rate these unreliable on their own.
