# Chart chooser

Contents: 1 Method · 2 Not a chart · 3 By message (FT Visual Vocabulary) · 4 By data type (data-to-viz tree) · 5 Thresholds · 6 Final pick

## 1. Method
data-to-viz's rule: "both data and context determine the appropriate chart." So use two lenses and take the overlap:
1. **Data type** (section 4) lists every chart that *can* show this data format.
2. **Message** (section 3) says which of those answers the question in the brief.
3. **Reader and medium** break ties: prefer the most familiar form that answers the question; prefer position and length encodings; check the form survives the target width.
Write the chosen form, the runner-up and why it lost.

## 2. Not a chart
| Situation | Use |
|---|---|
| 1-3 headline numbers | sentence or big number with its comparison (target, previous period, % change) |
| Reader looks up their own row, needs exact decision values, two-way lookup, or ranks with many columns | table (most readers read no more than ~3 rows: sort usefully, never alphabetically by default) |
| Mixed units across measures | table, or small multiples with own units |
| The pattern matters and so do exact values | chart plus table (or a table view) |
| The question is "who ranks first?" on geographic units | sorted bar, not a map |

## 3. By message (FT Visual Vocabulary)
| Message | When | Charts (default first) |
|---|---|---|
| Deviation | +/- from a reference: zero, target, long-term average; sentiment | diverging bar, diverging stacked bar (Likert), spine, surplus/deficit filled line |
| Correlation | relationship between 2+ variables; readers assume causation unless told otherwise | scatter, connected scatter, bubble, XY heatmap, column + line (not on two y-scales) |
| Ranking | position in an ordered list matters more than absolute value | ordered bar/column, lollipop, dot strip, slope, ordered proportional symbol |
| Distribution | how often values occur; shape or skew shows inequality | histogram, boxplot (+ points), violin, dot strip / beeswarm, population pyramid, barcode, cumulative curve |
| Change over time | trends; pick a period that gives context | line, column (few periods), slope (two points), area (one series), fan chart (uncertainty), calendar heatmap, connected scatter |
| Magnitude | size comparisons, usually counts or amounts | bar/column, paired bars, dot plot, lollipop, proportional symbol, isotype; parallel coordinates / radar only with care |
| Part-to-whole | how one whole splits; if only component sizes matter, use magnitude instead | stacked bar, 100% bar, treemap, waffle/gridplot, waterfall, pie/donut (2-5 parts, one whole) |
| Spatial | only when location or geographic pattern matters most | choropleth (rates), proportional symbol (counts), flow map, dot density, tile/hex or equal-area cartogram |
| Flow | volume of movement between states or places | Sankey, waterfall, chord, network |

## 4. By data type (data-to-viz decision tree)
Leaf names as on data-to-viz.com, defaults first.

**Numeric only**
- One numeric: histogram, density.
- Two numeric, not ordered, fewer than ~2000 points: scatter, box plot, histogram (each variable).
- Two numeric, not ordered, many points: 2D density / hexbin, scatter with marginal distributions, violin, density.
- Two numeric, one ordered (time or sequence on x): line, area, connected scatter.
- Three numeric, not ordered: bubble (third variable as area), box/violin per variable; 3D scatter or surface only interactive or for real surfaces.
- Several numeric, not ordered: correlogram (up to ~10 variables), heatmap, PCA/biplot, box/violin/ridgeline per variable, dendrogram.
- Several numeric, ordered: line (several series), area as small multiples, stacked area, streamgraph.

**Categorical only**
- One categorical (counts per level): bar, lollipop, waffle, treemap, circular packing; doughnut/pie for very few parts; word cloud only for decoration.
- Two independent lists, the question is overlap: Venn (up to 3 sets), UpSet plot beyond.
- Nested categories (World > Europe > Ireland): treemap, sunburst, circular packing, bar, dendrogram.
- Subgroups (every combination possible): grouped or stacked bar, heatmap, lollipop, grouped scatter, parallel plot, Sankey; spider only with care.
- Adjacency (who links to whom): network, chord, arc, Sankey, heatmap (matrix).

**Numeric + categorical**
- One numeric, one categorical, one value per group: bar (the site's tree labels this leaf "boxplot", a slip; its own story uses bars), lollipop, treemap, circular packing, waffle; doughnut/pie for very few parts.
- One numeric, one categorical, several values per group: boxplot (+ jitter), violin, ridgeline (6+ groups), density, histogram (up to ~3 groups overlaid, else facet).
- One categorical, several numeric, no order: grouped scatter, 2D density, box/violin, PCA, correlogram.
- One categorical, several numeric, one ordered: line, area, stacked area, streamgraph, connected scatter.
- Several categorical, one numeric, subgroups, one value per group: grouped/stacked bar, heatmap, lollipop, grouped scatter, parallel, Sankey.
- Same with several values per group: boxplot, violin.
- Several categorical, one numeric, nested: bar, treemap, sunburst, circular packing, dendrogram; several values per group: boxplot, violin.

**Maps**: background map; choropleth (a value per region: normalise); bubble map (lat/long + value as area); hexbin map (point coordinates, or a value per region as equal hexagons); connection map (origin and destination).

**Network**: edge list: network, chord, arc, Sankey, heatmap, hive. Hierarchy with values on leaves or none: dendrogram, treemap, circular packing, sunburst, Sankey. Values on edges: dendrogram, Sankey, chord. Connections across a hierarchy: hierarchical edge bundling.

**Time series**: one series: line, area, bar or lollipop (few periods), box/violin/ridgeline per period (seasonal distribution). Several series: line (highlight a few), heatmap (many series x time), stacked area / streamgraph (the total and rough shares matter), box/violin/ridgeline.

## 5. Thresholds (data-to-viz unless noted)
- ~2000 points: above it, scatter overplots; use transparency, hexbin, 2D density or sampling.
- ~5 lines: above it, spaghetti; highlight one or two, grey the rest, or small multiples.
- ~3 overlaid histograms/densities: above it, violin, boxplot, ridgeline or facets; always try several bin widths.
- Venn: 3 sets at most; UpSet from 4.
- Correlogram: ~10 variables at most.
- Circular barplot: only with ~40+ bars and an inner hole over half the radius; else ordinary bars.
- Treemap: annotate at most 3 hierarchy levels.
- Categorical colours: 5-8 at most (Wilke, Datawrapper, Urban); grouped bars 2-3 values per group, then dot plot (Datawrapper).
- Pie: 2-5 parts of a single whole, one dominant (UK Gov, Urban); otherwise bars.

## 6. Final pick checklist
- [ ] The comparison the reader must make is on a common position scale or a length from zero.
- [ ] The form fits the series and category counts above.
- [ ] Interaction needed? Treemap, circle packing, sunburst and streamgraph read far better interactive; in static output prefer bars or small multiples.
- [ ] The named chart's traps checked in `caveats.md`.
- [ ] Runner-up recorded with the reason it lost.
