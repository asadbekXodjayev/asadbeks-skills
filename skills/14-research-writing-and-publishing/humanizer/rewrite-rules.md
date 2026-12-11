# Rewrite rules (HUMANIZE)

Contents: 1 Hard constraints · 2 Edits in priority order · 3 Register profiles · 4 Never · 5 Fix loop for still-flagged sentences · 6 Final read

Treat the job as editing for style, not evading a detector. Detectors that are trained on humanizer output still catch text that was only optimised for a score. Structural edits are what change how the text reads, to people and to detectors alike.

## 1. Hard constraints
1. Keep every fact, number, unit, date, name, quote, citation, link, code span, formula and defined term exactly as written. Run `ai_check.py FILE --facts` first. Every item it lists must still be in the rewrite.
2. Keep how strong each claim is: may / might / will, some / most / all, "suggests" / "proves" stay as they are.
3. Add nothing new: no examples, anecdotes, sources, statistics or names. Where a personal detail would help and only the user knows it, put `[add: your example]` in the text and list it in the report.
4. Length must stay within ±12% of the original unless the user asks otherwise.
5. Keep the order of the points and the overall structure. Keep headings only if the original had them.
   - Structure means the sections, steps and their order, and the layout (an inline "1. … 2. …" list stays inline; one step per line stays that way). It does not mean the template inside them. Keep the step numbers, then rewrite each body freely: merge or split its sentences, and give each step a different opening (not "You can…" every time). Identical step bodies are what the detectors read as AI.
   - Headings the original had (lines of their own, or a bold "**1. Label:**" that works as one) stay, with their wording, as plain heading lines. The script will still flag them as chatbot formatting; that is expected, so say so in the report. A bold label at the start of a running sentence is not a heading: turn "**Label:** sentence" into a sentence that starts with the label's idea.

## 2. Edits in priority order
Rewrite whole sentences. Swapping single words leaves the AI skeleton in place.

1. **Remove the AI vocabulary and stock phrases** that the script names (patterns.md §1–2). Use the plain or precise word the context needs, never a fancier synonym.
   - "plays a crucial role in shaping" -> "shapes"
   - "a rich tapestry of cultures" -> "many cultures" (or name them, if the text does)
2. **Break the templates.** Templates mark AI text more strongly than single words.
   - Negative parallelism. "It's not just a tool — it's a force" -> say what it is: "It changes how teenagers see themselves."
   - Automatic lists of three. Keep a list only when there really are that many items; otherwise use two items, or one with detail.
   - Inflated significance. "stands as a testament to", "a pivotal moment", "setting the stage for" -> state the plain fact.
   - Tacked-on "-ing" commentary. "…, highlighting the need for balance." -> cut it, or make it a full sentence with a real subject: "That is why balance matters."
   - Vague attribution. "Studies show" / "experts say" -> name the source if the text has one; otherwise drop the false authority but keep the claim as reported, not asserted: "Critics argue X" -> "One objection is X" or "Some people say X", never a bare "X". Or put `[add: source]`.
   - Closings. Cut "In conclusion…" recaps, "Despite these challenges…" turns and upbeat morals ("the future is bright"). End on the last real point.
3. **Prefer verbs to nouns and finite clauses to "-ing" chains.** Instruction-tuned models use 2–5 times more participial clauses and 1.5–2 times more nominalisations than people do.
   - "The implementation of the policy led to an improvement in attendance" -> "Attendance improved once the policy started."
   - Use "is" and "has" instead of "serves as", "stands as" and "boasts".
4. **Vary the rhythm, not the average.** AI sentences cluster at 15–25 words. Mix in some short ones (3–8 words) and, where the register allows, an occasional long one (30+). Never write three sentences in a row of similar length. Keep the average near the register's normal (about 13–18 words in casual text, 18–25 in essays and reports): a text made only of short sentences reads as a different kind of template. Paragraph length follows content, so paragraphs should not all look the same.
5. **Make it specific using only what is already there.** Replace generic glosses with the concrete item the text already mentions (the actual number, place, name or example), and cut the general sentence around it.
6. **Cut signposting and over-explanation.** Drop runs of Moreover / Furthermore / Additionally / Firstly, restated topic sentences, and "This shows that…" echoes. Most transitions can simply be deleted.
7. **Choose natural words, not the most predictable ones.** Where two words fit equally, pick the less clichéd one a person in that register would use. Never pick a rare word just to be different: "tortured phrases" are a humanizer signature that detectors look for.
8. **Attribution and names the way people write them.** Use "said" or "says", not "notes" or "explains". Drop "Dr." and "Prof." unless the style needs them. Never invent stock names such as Sarah or Emily.
9. **Punctuation.** Em dashes go to about zero; use a comma, colon, brackets or a new sentence instead. Use straight quotes. Remove decorative bold and bullets from running prose; headings the original had follow §1.5.

## 3. Register profiles
Keep the original register unless the user names another. Making academic text chatty is a quality failure, not a fix.

| Register | Keep | Allowed | Banned |
|---|---|---|---|
| academic / report | formal tone, field terms, citations, hedging that matches the evidence | "I argue" / "we find" if the field uses it; precise technical words instead of AI vocabulary | contractions, fragments, slang, exclamation marks, rhetorical flourishes, invented examples |
| essay (school, application) | a clear position, formal or semi-formal tone | a rare rhetorical question, a few contractions, first person | listicle structure, moral endings, "In today's world" openers |
| blog / casual | the writer's voice | contractions, first person, short paragraphs, an occasional question, fragment or aside in brackets | listicle scaffolding, hype, emoji (unless the original had them) |
| email / professional | names, dates, numbers, commitments | ask first; short sentences; contractions | "I hope this email finds you well", padded sign-offs, headers; bullets unless there are 3 or more action items |
| explainer / how-to | the steps, their order, every instruction | "you", contractions, plain verbs, one short example the text already has | the same opener on every step, "Here's how…" lead-ins, recap and "Good luck!" endings |
| review | the verdict, prices, dishes or features, the rating | first person, contractions, an opinion stated flatly | stacked adjective lists ("thin, silky, and perfectly cooked"), "a must-visit", "hidden gem" |

The user's own writing is the strongest lever: matching a real person's rhythm beats any rule list. If they supply 2–5 passages they wrote in the same register, match their sentence length, word choice and paragraphing. Copy their style, not their content.

## 4. Never
- No typos, grammar errors, homoglyphs, zero-width characters, thin or odd spaces, or random article deletion. They barely move modern detectors, they damage the text, and detectors now flag them as tampering. The script warns when it finds them.
- No thesaurus swaps that read oddly, and no repeating the same substitution through the whole text.
- No switching register (academic to slangy, or the reverse).
- Never change what a claim means to make it sound more human.

## 5. Fix loop for still-flagged sentences
After each `--compare` run:
1. Restore every item under MISSING FROM REWRITE, word for word.
2. Every number under NEW NUMBERS must come from the original; delete any that do not.
3. Each still-flagged sentence: read its `why`, then rewrite that sentence and its neighbour so the rhythm changes too. Do not only delete the flagged word.
4. If the AI likelihood is still above 35% but few sentences are flagged, the document-level signals are to blame. Read every "pushes AI" line under "Strongest signals" and fix each one across the whole text, using only words already there (the length limit and "add nothing new" still win):
   - "very long sentences = 0": join two related sentences into one long one.
   - "brackets and semicolons = 0": move an existing clause into brackets, or join two sentences with a semicolon.
   - Then: low sentence-length variety, no contractions in a casual text, high nominalisation, signpost openers.
   - Never chase the model views (classifier, predictability) with one-word edits. The classifier can swing 30–60 points when a single "the" is deleted, so a drop won by micro-edits is noise and will not carry over to other detectors. Judge it across whole rounds, and keep only edits a careful editor would make anyway.
5. If the methods disagree, trust none of them alone; each fails on its own genres (the classifier on casual writing, the pattern scorer on formal academic writing, the predictability check on plain, formal and template prose). A view that stays high across rounds usually means the genre reads as AI to that kind of checker (apology emails and listicles for the classifier; case analyses and lab reports for predictability). Say so instead of rewriting the text into a different genre.
   - Predictability high: the text is easy to guess word by word. The honest fixes are the writer's own specifics (an example, a number, a source they actually used: ask, or leave `[add: …]`), fewer stock academic phrases, and sentence openings that differ. Never rare synonyms or typos: they raise perplexity but read as tortured phrases, which humanizer detectors look for.
   - Turnitin-style windows high in one region: the AI-like sentences are bunched. Rework that whole passage (§2), not only its flagged sentences.
6. Stop after 3 rounds. Keep the best round, not the last one. Report what is left; never force the number down by breaking the rules above.

## 6. Final read
Read the rewrite once as its author would say it aloud. Rework any sentence the author would not say in that register. Check the opening and closing sentences, which are where AI tells pile up.
