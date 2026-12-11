# Design and text

Contents: 1 Encoding · 2 Order and layout · 3 Colour · 4 Declutter · 5 Text · 6 By medium · 7 Story · 8 Where guides disagree

Rules here are the ones three or more of FT, Urban Institute, Datawrapper, Wilke, Storytelling with Data (SWD), Few and the UK Government Analysis Function agree on, unless marked. Sources: `sources.md`.

## 1. Encoding
- Accuracy ladder for quantities: position on a common scale > position on unaligned scales > length > angle/slope > area > colour lightness/saturation. Only 2-D position and length encode amounts well (Few); use the rest for secondary variables or when precision does not matter.
- Match the channel to the data type (Mackinlay, Munzner): magnitude channels (position, length, lightness) for ordered data; identity channels (spatial region, hue, shape) for categories. Hue is strong for categories and wrong for amounts.
- The ladder is a default for reading and comparing values. For gist tasks (which group is larger on average, where the cluster is) size or colour can work as well (Kim and Heer); choose by the task in the brief.
- Comparing is slow: readers make only a few comparisons per second and see what the maker sees far less readily than the maker assumes. Group and place the items to compare side by side, then highlight the one comparison that matters.
- Pre-attentive cues (colour, size, position, enclosure, added marks) are seen before reading. Spend them on the message only; one strong cue per chart.
- Keep conventions: up means more, darker or more opaque means more, time runs left to right. Avoid animation except for showing uncertainty or a sequence the reader controls.
- A difference between two lines is misjudged, more so as the slopes steepen. If the gap is the message, plot the gap.
- Gestalt: things close together, similar, enclosed or connected read as a group. Put what must be compared next to each other, on the same axis.
- A third numeric variable: colour, size or small multiples. Never a 3-D position axis (Wilke; exceptions: interactive 3-D, real 3-D objects).

## 2. Order and layout
- Sort bars by value (descending to stress the top, ascending to stress the bottom) unless categories have a natural order (time, ordinal, Likert, age bands). Never alphabetical by default.
- Bars wider than the gaps (Urban: bar about twice the gap). Horizontal bars when labels are long or categories are many, and on phones.
- Time runs left to right on the x-axis. Columns for a few periods, lines for many.
- Small multiples share identical axes and scales; label it loudly if they do not.
- Add reference lines for meaning: target, average, zero for change, 100 for an index, the diagonal for x = y.
- Aspect ratio: neutral, neither flattening nor exaggerating change (UK Gov). Cleveland's banking-to-45-degrees heuristic (average slope near 45 degrees) is a useful default for line charts. Same units on both axes means a 1:1 grid (Wilke).
- Ratios and multiplicative growth on a log scale; label the variable (not "log") and mark the base. Bars on a log scale must start at 1, so prefer dots there.
- Ticks: 5-10 major ticks at round numbers; time ticks every 1, 2, 5 or 10 units; gridlines at least 8px apart.
- Small multiples can be short: accuracy gains little beyond about 80px of panel height (Heer and Bostock), so more panels beat bigger panels.

## 3. Colour
- Three jobs (Wilke): distinguish (categorical), represent a value (sequential or diverging), highlight (accent plus grey).
- Grey-first emphasis: make everything grey, then colour only what the message needs. Do not grey a category that is as important as the coloured ones.
- Categorical: best at 3-5 hues, 7 or 8 at most. Beyond that, merge into "Other", emphasise a few, label directly, or split into small multiples. Never one hue per bar when the bars are one variable.
- Same entity, same colour across every chart in the report or dashboard; colour follows the entity, never its rank.
- Sequential: light = low, dark = high, one hue (or neighbouring hues). A one-hue gradient on unordered categories reads as a ranking; do not.
- Diverging: only with a meaningful midpoint (zero, target, neutral answer); two hues of balanced steps and a light-grey neutral middle.
- No rainbow or jet scales by default: they create false bands and exaggerate differences across hue boundaries. The one documented exception is exact value lookup on a continuous field map (Reda 2018); if a field convention demands it, keep a legend and say why.
- Avoid red/green as the only distinction; pair red with blue. No gender stereotypes (blue/pink).
- Small points and thin lines need bigger colour differences and fewer steps than large areas (Szafir); check the palette at the real mark size, not on swatches.
- Do not place a colour-coded mark on a colour-coded background: surrounding intensity shifts the perceived value.
- Vary lightness between categorical colours so they survive greyscale and colour-blind viewing.
- Okabe-Ito is colour-blind separable, but its orange, sky blue and yellow are below 3:1 on white: use them with direct labels or dark outlines, or on a dark background. Always run `scripts/check_palette.py`.
- Text stays in neutral ink (dark grey or black); colour the mark or a small key beside the text, not the words, unless the coloured text passes 4.5:1.

## 4. Declutter
Maximise data-ink within reason: too little context makes points "float in space" (Wilke). Remove, then add back only what helps:
- borders, background fills, drop shadows, 3-D, gradients, decorative icons;
- heavy, dark or dashed gridlines: keep thin light ones only when lookup precision matters, perpendicular to the value axis (vertical grid for horizontal bars);
- redundant legend (label directly), redundant axis (when every bar is labelled, drop the value axis and grid);
- extra precision: $3.8M, not $3,848,305.93; drop trailing zeros; 12.8k / 20m instead of "in millions" in the title.

Embellishment: imagery unrelated to the data distracts and can bias the reading; pictographs that *encode* the data (isotype icons, a relevant illustration in the margin) cost little and aid memory (Bateman 2010; Haroz 2015). Never put imagery behind the data.

## 5. Text
- **Title**: the takeaway in plain words, active, sentence case, left-aligned. Precise definitions go in the subtitle or note. One idea per title. If you cannot state the message in a sentence or two, simplify or split the chart (UK Gov).
- **Subtitle**: measure, unit, geography, period, population. State the unit once (subtitle or axis title), not on every tick.
- **Axis titles**: variable and unit. Keep text horizontal; never rotate category labels. Shorten them or switch to horizontal bars.
- **Direct labels** at line ends or on bars instead of a legend. If a legend is unavoidable, place it at the top, in the same order as the data, without a border.
- **Data labels**: selective (the endpoint, the extreme, the highlighted series). Label every bar only when you then drop the axis.
- **Annotation**: one to three notes on the event, threshold or outlier that explains the pattern. On phones, drop the least important.
- **Note line**: full source, data date, definitions of acronyms, n, method caveats; asterisks only for significance.
- **Sizes (web, Urban)**: title about 20px, subtitle 16px, legend 14px, axis and data labels 12px, source 11-12px. Use at most two text sizes inside the plot.
- **Numbers**: thousands separators, consistent decimals, right-aligned in tables; distinguish % from percentage points.

## 6. By medium
- **Dashboard** (Few): one screen without scrolling; most important view top-left; every number gets context (target, previous period, trend); show the variance, not two numbers to subtract; bullet graphs instead of gauges; subdued colours, bright only for alerts; no decoration; filters in one row above the charts they scope.
- **Slide**: one message per slide, stated as the title (SWD's Big Idea: a complete sentence with your point of view and what is at stake). Text 18px or more at 1920 px width; up to about 5 categories; build complex charts in steps.
- **Report or paper**: chart width equals text width; export vector (SVG/PDF) or raster at 300 dpi or more. In journals and books the title goes in the caption, which must stand alone (Wilke). Captions above tables.
- **Phone**: horizontal bars instead of 30 columns, fewer ticks, labels inside or above bars, the least important annotations hidden, legends replaced by direct labels; test at 360 px.
- **Print or greyscale**: lightness differences, not hue alone; patterns or line styles as the second encoding.
- **Interactive**: overview first, zoom and filter, details on demand (Shneiderman). Tooltips add detail but are never the only way to read a value; the key categories are visible without hover.

## 7. Story
- SWD process: understand the context, choose an effective visual, eliminate clutter, focus attention, think like a designer, tell a story.
- Three-minute test: say what the audience must know in three minutes without slides. If you cannot, the chart is not ready.
- "Where are your eyes drawn?": look away, look back. The eye must land on the message first.
- Working memory holds about four items; more series or colours than that need grouping, highlighting or splitting.
- In a sequence of charts, keep scales, colours and order constant so differences mean something.

## 8. Where guides disagree (defaults chosen here)
| Topic | Spread | Default here |
|---|---|---|
| Lines per chart | UK Gov 4, Urban 5-6 | about 4-5 highlighted, the rest grey or small multiples |
| Stacked segments | UK Gov 4, Urban 5-6 | 4-5; largest or key segment on the baseline |
| Pie | Few/SWD: avoid; Wilke: fine for one whole; UK Gov/Urban: 5 or fewer | 2-5 slices of one whole, one dominant, from 12 o'clock, labelled directly; else bars |
| Gridlines | Few/SWD: remove; Wilke: light context; UK Gov: up to 10 | thin light grid only when values are read off the axis |
| Title placement | on chart (Datawrapper, SWD) vs caption (Wilke for print) | on chart, except journal/book figures |
| Contrast | Datawrapper 2.5/4 vs WCAG 3/4.5 | WCAG: 3:1 marks, 4.5:1 text |
| Dashed lines | Wilke: avoid for identity; UK Gov: means forecast | reserve dashes for forecasts or projections |
