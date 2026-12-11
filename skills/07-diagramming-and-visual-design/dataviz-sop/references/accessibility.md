# Accessibility and equity

Contents: 1 Minimum bar · 2 Text alternatives · 3 Colour and contrast · 4 Palettes · 5 Interaction · 6 Responsive · 7 Equity (Do No Harm)

## 1. Minimum bar (every chart)
Chartability's 14 critical tests reduced to what applies to most charts:
- [ ] Contrast: marks and large text at least 3:1, regular text at least 4.5:1 against what they sit on (run `scripts/check_palette.py`).
- [ ] Not colour alone: direct labels, shapes, line styles or subtle patterns as a second channel (WCAG failure F13).
- [ ] Text alternative: short alt plus a longer description or table (WCAG 1.1.1).
- [ ] Title, summary or caption that says what the chart shows; reading level grade 9 or below.
- [ ] No text below 12px.
- [ ] A human-readable data table unless title and annotations already carry every value that matters.
- [ ] Interactive: works with keyboard and touch, not only a mouse; no flashing.
- [ ] Dense data explained, aggregated or split.

## 2. Text alternatives
- **Short alt** (Cesal): "[Chart type] of [type of data] where [reason / key finding]." Example: "Line chart of export shares 2015-2024 where China's share rises to 24% and Russia's falls to 12%." Keep it under ~160 characters (Urban); no "image of".
- Do not repeat the visible title, subtitle, source or notes in the alt. Put the source link in surrounding text.
- **Long description** for complex charts: scales, values, trends, outliers. Show it to everyone (a figcaption or text below), linked by `figure`/`figcaption` or an adjacent link; use `aria-describedby` only for plain text.
- **Table**: a real `<table>` with `<caption>` and `th scope`, never an image of a table. Numbers right-aligned, same decimals.
- Which to give (UK Gov): exact values matter, a table; the message matters, text; both, both. Never read out every point.
- Maps: give the main message plus the top and bottom regions, not a description of shapes.
- Live charts: a general description, updated when data changes.
- When the chart has an alt, mark the drawing itself `aria-hidden` so screen readers do not read stray SVG text.
- In matplotlib/PNG output, write the alt text into the reply or the document caption; the image cannot carry it.

## 3. Colour and contrast
- **WCAG 1.4.11**: every graphical object needed to understand the chart (each line, bar, slice, needed gridlines) at least 3:1 against adjacent colours. Lines need 3:1 against the background, not against each other. 2.999 fails. Exempt when labels or a following table carry the same information. Fix a failing slice with a darker border; avoid very thin lines (anti-aliasing fades them).
- **WCAG 1.4.3**: labels, legends, annotations at least 4.5:1; large text (24px, or 18.5px bold) at least 3:1. Charts get resized, so 4.5:1 for all chart text is the safe default (UK Gov).
- **WCAG 1.4.1**: hues that also differ in lightness by at least 3:1 count as a second cue, but if the reader must identify a specific colour another cue is required.
- Labels in black or dark grey. Axis lines at least 3:1 (#595959 passes); light gridlines (#D9D9D9) are exempt when not needed to read values.
- Check greyscale; use thicker lines for mild colour-vision deficiency.
- Colour-vision deficiency: about 1 in 12 men and 1 in 200 women (around 8% / 0.5%); red-green is the common type, tritan is rare.

## 4. Palettes
- **Okabe-Ito**: #E69F00 orange, #56B4E9 sky blue, #009E73 bluish green, #F0E442 yellow, #0072B2 blue, #D55E00 vermilion, #CC79A7 reddish purple, #000000 black. Colour-blind separable; on white, orange (2.25:1), sky blue (2.31:1) and yellow (1.32:1) fail 3:1, so outline them, label directly, or skip them.
- **UK Gov categorical** (ordered so neighbours stay 3:1 apart): #12436D, #28A197, #801650, #F46A25, #3D3D3D, #A285D1; for two series #12436D and #F46A25.
- **Sequential / continuous**: viridis family (viridis, magma, inferno, plasma, cividis; cividis is the most CVD-robust). Not turbo or jet for ordered data.
- **ColorBrewer**: all sequential schemes CVD-safe; diverging RdBu, PiYG, PRGn, RdYlBu, BrBG, PuOr safe; Spectral and RdYlGn unsafe from 6 classes; qualitative Set2/Dark2 safe only at 3 classes, Paired at 3-4.
- A brand palette: run `python -I scripts/check_palette.py "<hexes in series order>" --bg "<surface>"`; use `--pairs all` for scatter, maps and small multiples where any two colours can meet.

## 5. Interaction (HTML/JS)
- One Tab stop into the chart, arrow keys within it, Space/Enter to activate; never one Tab stop per mark. Custom keys only while the chart has focus.
- Focus indicator at least 2px and 4.5:1.
- Targets at least 24x24 CSS px; dense marks need a nearest-point layer or a table equivalent.
- Tooltips, legend toggles, filters, zoom and brushing all have keyboard and touch equivalents; brushing/zoom also a standard control (inputs, buttons).
- Data-change transitions 250 ms to 2 s; anything longer or looping can be paused; respect `prefers-reduced-motion`.
- Announce live updates, throttled. Titles, captions and sources in HTML text, not baked into the image.
- Sizes in rem/em so charts scale with the user's font size; honour user stylesheets and forced-colors.

## 6. Responsive
- Reflow at 320 CSS px without two-dimensional scrolling; text never below 12px.
- At narrow widths: fewer ticks and gridlines, compact number formats, no rotated labels, drop background series, shorten or move annotations below, direct labels or a short legend above.
- Rotate wide layouts: columns become horizontal bars; very long time series may run vertically.
- Hover tooltips need a tap and keyboard equivalent. Keep chart width near the text column.

## 7. Equity (Urban Institute "Do No Harm", Schwabish and Feng)
- Order groups on purpose (focus community, magnitude, sample size, or stated reason), not the source file's order; never put White or Men first by default.
- People-first, self-identified labels ("people who are incarcerated", "a larger share of the Black population"); footnote why a term was chosen.
- "Other": do not lump small groups by reflex; if combined, check they behave alike and list who is included; consider labels such as "Additional groups".
- Colours: no skin tones, no pink/blue for gender, no palette that sets one group against "everyone else", no graduated shades for unordered groups.
- Say who is missing: groups dropped for small n, categories the source did not collect.
- Framing: do not make one group the baseline everyone is measured against; when the cause is structural, the title says so rather than implying a group deficit.
- Empathy check: "If I were one of the data points, would I feel offended?"
