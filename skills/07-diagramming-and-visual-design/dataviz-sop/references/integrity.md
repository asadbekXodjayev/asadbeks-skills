# Integrity: honest charts

Contents: 1 Baselines and axes · 2 Scales · 3 Area, size, 3D · 4 Fair comparison · 5 Time windows · 6 Distribution and uncertainty · 7 Maps · 8 Claims · 9 Quick numeric checks

Mode: strict. A chart that misleads is wrong however good it looks. Evidence for each rule: `sources.md`.

## 1. Baselines and axes
- Bars, columns, areas and filled lines start at zero, always; never break a bar axis. Length and area *are* the value (proportional ink). If the differences are tiny, do not truncate: switch to a dot plot, range plot or line, or plot the differences themselves.
- Lines, dots and scatter may start above zero when the variation is the point; leave roughly a quarter to a third of the plot as space below the lowest point (ONS), and add the zero line if values come near it.
- A broken axis is only for line charts: visible break symbol, break at a round number, mention it in the text and alt.
- Bars on a log scale represent ratios and start at 1; prefer dots for amounts on a log scale.
- Never invert an axis or reverse time unless that is the field's convention, and then label it.
- Truncation exaggerates perceived differences even when readers can see the axis labels; axis-break symbols do not remove the effect. Do not rely on labels to "undo" a misleading baseline.

## 2. Scales
- One y-scale per plot. Dual axes let the maker choose where the lines cross and invent correlations; in a 2024 test readers answered dual-axis line charts correctly 16% of the time against 81% for the plain version. Use panels sharing the x-axis, index both series to 100 at a common start, or a scatter of one against the other. Accepted exceptions: a pure unit conversion (C/F) and a Pareto chart. If the user insists (expert readers looking for local co-movement), colour each axis label like its series, start both axes honestly, and note that the crossing points mean nothing.
- Never switch scale mid-axis (linear to log).
- Log scale only for ratios or multiplicative growth, labelled with the variable and base; write "log scale" in the subtitle when the readers are not specialists.
- Small multiples share the same scale; if not, label "independent scales" visibly.
- Aspect ratio neutral: do not squash a line chart flat or stretch it tall to change how dramatic the trend looks.

## 3. Area, size, 3D
- Symbols scale by area (radius proportional to the square root of the value), with a size legend.
- Pictograms scaled in two dimensions square the apparent change (cube it in 3-D). Use repeated icons (isotype) or bars.
- No 3D for 2-D data: perspective changes apparent size by position and hides values.
- Pie and arc segments, treemap tiles and bubbles are compared imprecisely; when exact comparison matters, label values or use bars.

## 4. Fair comparison
- Groups of different size: compare rates, shares or per-capita values, not raw counts (and say which in the subtitle). Show the count too when the absolute size matters.
- Percent change: pair it with the absolute numbers ("+18%" may be 6 to 7 per 100).
- Risk and probability for lay readers: absolute rates, not relative; frequencies ("3 out of 10"), not percentages; icon arrays with the same denominator.
- Money across years: state nominal or real (deflated, base year); currency and exchange-rate basis for cross-country.
- Shares: check the denominator. A volatile component (one commodity, one partner, one outlier month) swings every share; say so, or show shares excluding it alongside.
- Indexing (=100 at a base period) compares growth of series on different scales; name the base period and check it is not unusual.
- Percentages that do not sum to 100 (rounding, multi-select) are explained in the note.
- Simpson's paradox: an overall trend can reverse inside every subgroup. When a confounding grouping exists, show the subgroups.

## 5. Time windows
- Do not start or end at an unrepresentative point (a crash, a spike, a one-off) unless that is the subject.
- The window must be long enough for real change to show, and fixed for a reason other than the result.
- When a zoomed window is the message, show the full history alongside or state it in the note.
- Respect real time spacing: unevenly spaced dates on an evenly spaced axis distort the trend. Do not join a line across missing periods.
- Dashed lines read as forecast or provisional: use them only for that, and label the forecast start.

## 6. Distribution and uncertainty
- Look before aggregating: very different datasets share the same mean, SD and correlation. Plot the raw points or the distribution first.
- A mean or bar alone hides spread, shape and n. With several observations per group use box + points, violin, beeswarm or a dot plot with intervals; show n per group, always when groups are unequal or small.
- Estimates, survey results, forecasts and model outputs carry uncertainty: show intervals, bands or a fan chart, and say what they are (SD, SE, 95% CI, prediction interval). Even researchers misread error bars (overlapping 95% CIs taken as "not significant"); do not invite significance judgements from overlap.
- Do not draw means as bars when uncertainty matters: values inside the bar look more likely ("within-the-bar" bias). Use points with intervals, gradient intervals or violins.
- For lay readers avoid bare error bars (read as the data's range) and hard-edged bands (read as safe/unsafe lines). Show countable outcomes: quantile dot plot, icon array, "18 of 20 outcomes", graded bands; animated hypothetical outcomes where motion is acceptable.
- If the interval includes zero, the chart and title do not claim a change.
- Small samples: report n ("80%" of 10 is not "80%" of 10,000); grey out or footnote estimates below a stated reliability threshold.

## 7. Maps
- A choropleth of counts shows where people live: map a rate (per capita, per area) or use proportional symbols for counts.
- Classed choropleths: the class breaks change the story; use round, stated breaks (quantile, equal interval or meaningful thresholds) and say which.
- World thematic maps use an equal-area projection; Mercator inflates high latitudes.
- Missing data are hatched or grey and named in the legend, never shown as zero.

## 8. Claims
- Titles and annotations state only what the data shows. Correlation is not causation; two points are not a trend; one period is not a pattern.
- A finding-style title steers what readers remember and conclude: slanted titles made viewers draw opposite messages from the same chart, and recall followed the title more than the data. So the title must be the accurate reading, with any important caveat in the subtitle.
- Do not hide data that contradicts the message; show it and explain it.
- Name the source, the data date and any adjustment so the chart can be checked.

## 9. Quick numeric checks
- **Lie factor** (Tufte) = size of effect in the graphic / size of effect in the data. Target 1; outside 0.95-1.05 is distortion. Compute it for any bar, area or symbol where the baseline or scaling was customised.
- Bar heights: plotted pixel ratio of two bars equals the ratio of their values.
- Shares in a part-to-whole chart sum to 100% (or the note says why not).
- Axis limits in code: search for `ylim`, `set_ylim`, `domain(`, `min:` and `beginAtZero: false`, and check them against the rules in section 1.
