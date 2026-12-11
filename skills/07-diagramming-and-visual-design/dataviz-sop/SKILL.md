---
name: dataviz-sop
description: Standard operating procedure for any visual that shows data - decides whether a chart is needed, picks the form from the question and the data types (data-to-viz decision tree, FT Visual Vocabulary), runs integrity checks (zero baselines, normalisation, uncertainty, honest scales and windows), then design, finding-style titles and annotation, accessibility and a pre-ship critique. Use when creating, choosing, redesigning, reviewing or critiquing any chart, graph, plot, dashboard, KPI view, map, infographic or report figure in any tool (HTML/SVG/React, d3, Chart.js, Recharts, plotly, matplotlib, seaborn, ggplot, Excel, PowerPoint, BI), when the user asks which chart to use, asks to visualize, plot or present data, or says a chart is confusing, misleading or ugly. Runs before dataviz (palette and mark rendering) and scientific-visualization (journal formatting).
---

# Data visualization SOP

Mode: guided. The step order is fixed; the choices inside each step depend on the data, the reader and the medium. Step 4 (integrity) is strict.

| Need | Open |
|---|---|
| Which chart for this question and data: tree by data type, by message, not-a-chart cases | `references/chart-chooser.md` |
| Honest scales, baselines, normalisation, uncertainty, time windows, maps | `references/integrity.md` |
| Encoding, order, emphasis, colour roles, text and annotation, small multiples, dashboards, slides, mobile | `references/design-and-text.md` |
| Alt text, table twin, colour-blind palettes, keyboard, equity in labels and order | `references/accessibility.md` |
| Known traps of a named chart (pie, donut, spaghetti, dual axis, radar, 3D, stacked area, Venn, boxplot, word cloud...) | `references/caveats.md` |
| Reviewing an existing chart: scorecard and report format | `references/critique.md` |
| Where a rule comes from (papers, style guides) | `references/sources.md` |
| Contrast and colour-blind separation of a palette | run `python -I scripts/check_palette.py "#hex,#hex" --bg "#hex"` from this skill's folder (add `--pairs all` for scatter/maps, `--text` for coloured text); exit 1 means a FAIL to fix |

Neighbours: this SOP decides *what* goes on the chart and *whether it is honest*. When the `dataviz` skill is present and the output is HTML/React/SVG, take palette tokens, mark specs and hover behaviour from it at steps 5-7; where the two differ on rendering details, `dataviz` wins. `scientific-visualization` owns journal figure specs; `matplotlib`/`seaborn` own library API; `a11y-audit` owns a full app WCAG audit.

## Checklist (copy into your working notes and tick; the final answer shows only the delivery note)
- [ ] 0 Brief: question, message, reader, medium, explore or explain
- [ ] 1 Need: chart, or a number / table / sentence instead
- [ ] 2 Data profiled: variable types, grain, n, units, missing, outliers, denominator
- [ ] 3 Form chosen, with the runner-up and why it lost
- [ ] 4 Integrity checks pass
- [ ] 5 Design: order, emphasis, colour by job, declutter, layout
- [ ] 6 Words: finding title, subtitle with unit, direct labels, annotation, source note
- [ ] 7 Access: text alternative, table twin, palette script PASS, never colour alone
- [ ] 8 Rendered, looked at, critiqued, fixed (max 3 rounds)

Explore mode (quick plots only the analyst sees) runs steps 0, 2, 3, 4 and skips polish. Critique mode (reviewing someone's chart) goes straight to `references/critique.md`.

## 0. Brief - write it before any code
```
Question: what the reader must be able to answer, as a question
Message:  the answer in one sentence (or "explore" if unknown yet)
Reader:   who, how expert, how long they look (glance, slide ~10 s, report, interactive)
Medium:   html / png in Word / 16:9 slide / phone / print, light or dark, colour or b/w
```
The same table needs a different chart for "who is biggest?", "what changed?" and "what share?". If the user gave no question, infer the likeliest one from their words and state it; ask only when two plausible questions need different charts.

## 1. Is a chart needed?
- One to three numbers: a sentence or a big number with its comparison (vs target, vs last period). A one-bar chart or a two-slice pie is never the answer.
- The reader must look up exact values, or the measures have mixed units: a table.
- The shape, trend, gap, ranking or relationship *is* the point: a chart.
- Both: chart plus table (or table view in interactive output).

## 2. Profile the data before choosing
- Type each variable: quantitative, ordinal, nominal, temporal, geographic, relational (network/flow), hierarchical. Count rows, groups, series, time points and n per group.
- Look at the raw distribution before summarising: identical means and correlations can hide entirely different shapes (Anscombe, Datasaurus).
- Check grain, units, currency (nominal or real), missing values and how they are handled, outliers, data vintage, and the denominator: is a total, rate or share the fair comparison, and does one volatile component swing the total?
- Write the caveats you find; they go into the note line at step 6.

## 3. Pick the form
Put the comparison the reader must make on a common position scale; position beats length, which beats angle, area and colour intensity (Cleveland and McGill; Heer and Bostock). Defaults:

| Message | Default | Usually wrong |
|---|---|---|
| Compare categories | sorted horizontal bar; dot plot or lollipop when many | pie with many slices, 3D, radar |
| Change over time | line (highlight up to ~5 series, grey the rest); columns for few periods | spaghetti of many coloured lines |
| Part of a whole | one stacked/100% bar, sorted bars of shares, treemap for hierarchy; pie only for 2-5 parts of one whole | comparing donuts side by side |
| Distribution | histogram or density (one group); box + jittered points, violin or ridgeline (several) | bar of means with no spread |
| Relationship of two measures | scatter (+ trend line if justified); hexbin / 2D density when points overlap | two lines on two y-axes |
| Ranking or rank change | sorted bar or lollipop; slope chart / bump chart for change | unsorted bars |
| Deviation from a reference | diverging bar from the reference line | two separate bars per item |
| Geography | choropleth of rates; proportional symbols for counts; tile/hex map when area misleads | choropleth of raw counts |
| Flow / network | Sankey, chord (few nodes), arc diagram, network | an unreadable hairball |

Anything outside this table, more than one numeric variable, or a doubt: open `references/chart-chooser.md`. Record the chosen form, the runner-up and why it lost in one line.

## 4. Integrity - strict
Never:
- Start bars, columns or areas anywhere but zero; their length is the value. Lines and dots may zoom, but state the range when it is narrow.
- Put two y-scales on one plot. Use panels sharing the x-axis, index both to 100, or a scatter.
- Use 3D, perspective, exploded or shadowed slices for data.
- Scale symbols by radius or height; scale by area.
- Map raw counts as a choropleth; map a rate, or use proportional symbols.
- Pick a time window or axis range that flips the story; show the full range or justify the window in the note.
- Show a mean or total alone when spread or sample size changes the reading; show the distribution, n or an interval.
- Compare money across years without saying nominal or real, or groups of very different size by raw counts.
- Use a rainbow scale for continuous data; use one hue, or a perceptually uniform map (viridis family).
- Give small multiples different y-scales without labelling them as independent.
- Write a title that claims more than the data shows (cause from correlation, a trend from two points).
Details, edge cases and evidence: `references/integrity.md`.

## 5. Design
- Order categories by value unless they have a natural order (time, ordinal, Likert, age bands).
- One accent colour on what matters, grey for context; the eye lands on the message first.
- Colour by job: categorical for identity (6-8 hues at most, fixed per entity), sequential one hue light to dark for magnitude, diverging two hues with a neutral midpoint at a meaningful value, accent plus grey for emphasis. Run `scripts/check_palette.py`.
- Cut what does not carry data: borders, backgrounds, heavy or dashed gridlines, redundant legends, extra decimals, decorative icons.
- Label directly instead of a legend where it fits; keep text horizontal (long category names mean horizontal bars).
- Too many series: small multiples on a shared scale, not one tangled chart.
- Medium-specific rules (dashboard, slide, report, phone, print): `references/design-and-text.md`.

## 6. Words
- Title states the finding in plain words ("China's share rose to 24% while Russia's fell to 12%"). Use a neutral descriptive title where the data refreshes (live dashboards) or the convention demands it (journal captions). Readers remember the title's claim, so it must not outrun the data.
- Subtitle: what is measured, unit, period, population.
- Axis labels carry units; annotate the one to three events, thresholds or outliers that explain the pattern.
- Note line: source, data date, definitions, n, and the caveats from step 2.

## 7. Accessibility
- Text alternative: chart type + what data + the key finding; link or attach the table. Complex charts get a longer description.
- Never encode meaning in colour alone: add direct labels, shapes, line styles or patterns.
- Contrast: marks at least 3:1 against the background, text at least 4.5:1. Run the script, do not judge by eye.
- Interactive: every value reachable without hover (labels or table), keyboard focus works, motion respects reduced-motion.
- Details and palettes: `references/accessibility.md`.

## 8. Render, look, critique
Render it and look at the actual output (open or screenshot) at the size the reader will see. Check collisions, clipping, legibility, narrow width, dark mode and greyscale print where relevant. Score it with `references/critique.md`, fix every FAIL, re-render; stop after 3 rounds and report what remains.

## When the request itself breaks a rule
A 3D pie, a dual axis, a 12-slice donut: say in one sentence what the reader would misread, build the better form, and offer the requested version once, with the least harmful mitigation, in case the user has a constraint you do not know. Never swap silently.

## Delivery note (at most 6 lines in the reply)
Question and message · form chosen and the runner-up rejected · integrity notes (baseline, normalisation, data caveats) · checks run (palette script result, rendered and viewed, text alternative) · what the user still has to decide.
The final answer leads with the result (file, finding, anything the user must check) and ends with this note. Do not paste the ticked checklist or restate the procedure: the reader wants the chart and its caveats, not the method twice.
