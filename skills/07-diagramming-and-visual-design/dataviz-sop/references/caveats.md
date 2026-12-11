# Caveats: known traps by chart and topic

Contents: 1 By chart type · 2 Colour · 3 Labels and text · 4 Maps · 5 Dashboards and sequences · 6 Calculation

Mostly from data-to-viz.com's caveat collection (61 cards), with fixes. Format: trap - why - fix. Honesty rules (baselines, windows, normalisation, uncertainty) live in `integrity.md`.

## 1. By chart type
- **Pie / donut**: angles and areas are read badly; 3D, exploded slices, side legends, many slices and shares not summing to 100% make it worse - bars (best), lollipop (many values), treemap (composition). Acceptable for 2-5 parts of one whole, one dominant, labelled directly.
- **Donuts side by side** to compare wholes - a 100% stacked bar per whole, or grouped bars.
- **Spaghetti** (more than ~5 lines) - highlight one or two, grey the rest; or small multiples; or both.
- **Stacked bar / stacked area / streamgraph**: only the bottom series and the total share a baseline; the rest needs mental arithmetic and creates optical illusions - fine for the total and rough shares; for individual groups use lines (few) or small multiples (many). Put the key series on the baseline.
- **Grouped bars**: bars inside a group must sit closer than the groups. Two values per item - dumbbell plot (shows the gap, half the ink). More than 3 values per group - dot plot.
- **Many long bars** (Moire effect) - lollipop.
- **Radial / circular barplot**: outer bars look longer by construction - ordinary bars or lollipop; circular only with ~40+ bars, a large inner hole and a scale.
- **Radar / spider**: shape depends on category order and scales, no ranking, area grows quadratically, unreadable past 2-3 series - one series: ordered bar or lollipop; two: paired bars or dumbbell; a few: faceted bars; many or mixed scales: parallel coordinates.
- **Boxplot alone**: hides n and shape (bimodality) - add jittered points (small n), violin or raincloud (large n), show n per group.
- **Bar of means with error bars** ("dynamite plot"): hides outliers, shape, unequal n, and SD vs SE vs CI is ambiguous - show the points (box + jitter, violin, dot plot with interval); always name the interval.
- **Histogram / density**: bin width or bandwidth changes the story - try several; overlay at most ~3 groups, else violin, ridgeline or facets.
- **Scatter with many points** (overplotting): smaller dots, transparency, hexbin / 2D density / contours, sampling, highlight one group, facets, jitter only when an axis is discrete, marginal distributions.
- **Scatter for ordered x** (time, sequence) - connect the dots: a line.
- **Bubble**: size by area, not radius; show a size legend; draw large bubbles beneath small ones.
- **Venn**: schematic only, at most 3 sets - UpSet plot from 4 sets.
- **Word cloud**: length of word and position distort size - sorted bars; word clouds only as decoration.
- **3D anything**: distorts and hides - 3D bars: plain bars; 3D pie: no pie; static 3D scatter: bubble or colour gradient. Interactive 3D scatter: perhaps. Altitude-like surface: acceptable.
- **Heatmap**: normalise rows or columns first when scales differ, then reorder by clustering or by value, not alphabetically.
- **Sankey / chord**: drop weak flows to cut clutter; order nodes to minimise crossings; explain chord diagrams step by step.
- **Treemap / sunburst / circle packing**: area and angle judgements are weak - label values; fine for hierarchy overview, poor for precise comparison; prefer interactive.
- **Gauges** on dashboards - bullet graph or a number with target and delta.
- **Dual y-axis** - see `integrity.md`: panels sharing x, index to 100, or scatter.

## 2. Colour
- Random colour per bar distracts and implies groups that do not exist - one colour; colour only to group, highlight, or show a gradient.
- Categorical colours on numbers have no order - sequential light-to-dark.
- A gradient on unordered groups implies a ranking - distinct hues.
- Too many colours kill the story - grey everything, colour only what matters.
- Rainbow scales create false bands and a glaring yellow - perceptually uniform single-hue or viridis-type scale.
- Diverging data (meaningful midpoint) - diverging palette, light neutral at the midpoint.
- Pure flashy RGB colours are harsh and bad for colour-blind readers - softer, slightly desaturated colours.
- Red/green as the only contrast - blue/orange, plus direct labels.
- Background: light mode high-luminance low-saturation; dark mode a softened dark, not pure black.

## 3. Labels and text
- Rotated or vertical category labels - horizontal bar or lollipop (time and ordinal ranges may stay on x).
- Legend far from the data - direct labels at line ends or on bars.
- Labels drawn over the data - place them in empty space (end of the line, outside the bar end).
- Every tick labelled - round steps, minor ticks unlabelled. Dates at regular intervals with the year shown.
- Long numbers - round; drop an axis that only repeats the data labels.
- No annotation on an explanatory chart: readers give it under five seconds - annotate the takeaway.
- Text under 12px (data-to-viz suggests 14px for text meant to be read); more than two fonts.

## 4. Maps
- Maybe you do not need a map: "who ranks first?" is a sorted bar.
- Raw counts on a choropleth show where people live - rates per capita/area, or proportional symbols for counts.
- Mercator inflates high latitudes - equal-area projection (e.g. Equal Earth) for world thematic maps.
- Small regions vanish - markers and labels, or a tile/hex map.
- Missing data shown as zero or the lowest class - neutral grey hatching, named in the legend.
- Moving or dropping regions to fit the layout - keep geography faithful or say why not.
- Cartograms need an explanation and ideally the normal map beside them.

## 5. Dashboards and sequences
- Same entity, same colour in every chart; colour never re-assigned on filter.
- Charts that are compared share the y-axis.
- Leave margins between charts; align to shared edges.
- Linked charts: hovering an item highlights it everywhere.
- Hard chart types should have a switch to an easier alternative or a table.

## 6. Calculation
- Percentages that do not sum to 100 (rounding, multi-select) - say why in the note.
- Shapes drawn by eye - compute every arc, bar and area from the data.
- Mental arithmetic required (difference of two lines, ratio of two bars) - plot the derived quantity directly.
- Evenly spaced bars for unevenly spaced dates - a true time scale.
