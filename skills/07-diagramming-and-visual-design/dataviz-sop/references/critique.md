# Critique a chart

Contents: 1 Method · 2 Scorecard · 3 Severity · 4 Report format

Use for reviewing someone else's chart and as step 8 of the SOP for your own.

## 1. Method
1. Reconstruct the brief: what question does the chart claim to answer, for whom? If you cannot tell in five seconds, that is the first finding.
2. Read the code and data, not only the picture: axis limits, aggregation, filters, sample sizes, denominators, colour maps, what was dropped.
3. Score every row below PASS / WARN / FAIL / n.a. with evidence (file:line, a value, a pixel position).
4. Rank by severity (section 3), then give the fixed chart or code, with every fix traceable to a finding.
5. Render the fix and look at it before handing it over.

## 2. Scorecard
Rows are grouped by Cairo's qualities of a good chart: truthful, functional, beautiful, insightful, enlightening, plus accessible.

**Truthful (integrity, see `integrity.md`)**
- T1 Bars, columns and areas start at zero; a zoomed line or dot axis is stated.
- T2 One y-scale per plot; facets with independent scales are labelled.
- T3 Fair comparison: rates, shares or per-capita where group sizes differ; nominal vs real stated for money over time.
- T4 Spread, n or uncertainty shown wherever it changes the reading (small or unequal samples, estimates, forecasts).
- T5 Full time window, or the chosen window justified in the note.
- T6 Symbol sizes scale by area; no 3D, perspective, exploded or shadowed slices.
- T7 The title and annotations claim only what the data shows.

**Functional (form, see `chart-chooser.md`)**
- F1 The form answers the brief's question (comparison, trend, share, distribution, relationship...).
- F2 The comparison that matters sits on a common position scale.
- F3 Categories sorted by value, or kept in their natural order.
- F4 Series count readable: about five highlighted at most, otherwise grey context or small multiples.

**Beautiful (clarity, see `design-and-text.md`)**
- B1 Title states the finding; subtitle gives measure, unit, period.
- B2 Axis labels with units; numbers formatted (separators, sensible decimals, % vs percentage points).
- B3 Direct labels where they fit; no redundant legend.
- B4 Recessive grid and axes; no borders, backgrounds, drop shadows or decoration.
- B5 One accent on the message, grey for context; colour by job.
- B6 Legible at target size: no collisions, clipping or rotated category labels.

**Accessible (see `accessibility.md`)**
- A1 Text alternative present (type + data + finding).
- A2 Meaning never carried by colour alone.
- A3 `scripts/check_palette.py` PASS (contrast and colour-blind separation).
- A4 Values reachable without hover; table twin for value-heavy charts.

**Insightful and enlightening (context)**
- I1 A comparison point exists (target, benchmark, previous period, average).
- I2 Annotation explains the pattern's key events or outliers.
- I3 Note line: source, data date, definitions, n, caveats.

Quick lens (Cairo, *How Charts Lie*): a chart lies by poor design, dubious data, insufficient data, concealed or confused uncertainty, or by suggesting a pattern that is not there. Ask each once.

## 3. Severity
1. **Misleading** (any T row FAIL): the reader leaves with a wrong belief. Fix before anything else.
2. **Wrong form** (F rows): the reader cannot answer the question, or answers it slowly and imprecisely.
3. **Excludes readers** (A rows): some readers cannot use the chart at all.
4. **Clutter and polish** (B and I rows): slower, less memorable, less trusted.

Verdict: **ship** (no FAIL), **fix first** (FAILs only in B/I or a single A), **redo** (any T or F FAIL that changes the form).

## 4. Report format
```
Chart: <name>   Verdict: ship | fix first | redo
Question it should answer: <one line>

Findings, most severe first
1. [FAIL T1] <what is wrong> - <evidence: file:line or value> - <what the reader would misread> - Fix: <change>
2. [WARN B3] ...

Fixed version: <path or code block>
Not checked: <e.g. accuracy of the source data, rendering on mobile>
```
Keep findings to the ones that change the reading; merge cosmetic nits into one line. One line per finding (what, evidence, fix); longer reasoning goes into comments in the fixed file. Keep the whole reply under about 600 words unless the user asked for depth.
