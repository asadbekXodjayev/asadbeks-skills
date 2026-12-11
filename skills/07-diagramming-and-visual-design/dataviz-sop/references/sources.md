# Sources

Contents: 1 Practitioner guides · 2 Perception and encoding · 3 Integrity · 4 Colour · 5 Titles and memory · 6 Uncertainty · 7 Frameworks · 8 Accessibility and equity · 9 Known gaps

Compiled 2026-11 from the pages and papers themselves. Cite these when explaining a rule to a user; do not invent others.

## 1. Practitioner guides
| Source | Gives this SOP |
|---|---|
| data-to-viz.com (Holtz and Healy) | decision tree by data type, 61 caveats with fixes, thresholds (2000 points, 5 lines, Venn 3 sets) |
| FT Visual Vocabulary, github.com/Financial-Times/chart-doctor | nine message categories and their charts |
| Urban Institute Data Visualization Style Guide, urbaninstitute.github.io/graphics-styleguide | text sizes, series limits, legends, notes, colour counts |
| Datawrapper Academy and blog (datawrapper.de/blog) | colour use, text and titles, chart choice, tables, zero baselines, mobile |
| Wilke, *Fundamentals of Data Visualization*, clauswilke.com/dataviz | proportional ink, colour pitfalls, redundant coding, overplotting, no 3D, uncertainty, captions |
| Knaflic, *Storytelling with Data* (storytellingwithdata.com) | six-step process, Big Idea, three-minute story, declutter steps |
| Few, perceptualedge.com (*Show Me the Numbers*; dashboard pitfalls; bullet graph spec) | table vs graph, message types, dashboard rules |
| UK Government Analysis Function, "Data visualisation: charts" and "colours" | series limits, alt text vs table, categorical palette, axis breaks |
| ONS service manual, axes and gridlines | non-zero line axes, gap below lowest point |

## 2. Perception and encoding
- Cleveland and McGill 1984, *JASA* 79(387), doi:10.1080/01621459.1984.10478080: ranking of elementary perceptual tasks; position on a common scale best.
- Heer and Bostock 2010, *CHI*, doi:10.1145/1753326.1753357: crowdsourced replication; area worst for precision; gridlines at least 8px apart; little gain above 80px chart height.
- Mackinlay 1986, *ACM TOG* 5(2), doi:10.1145/22949.22950: expressiveness and effectiveness; rankings per data type (hue strong for nominal, weak for quantitative). Extension not empirically tested by the author.
- Munzner 2014, *Visualization Analysis and Design*; Munzner 2009 nested model, *IEEE TVCG* 15(6): what-why-how; magnitude vs identity channels; most important attribute on the best channel.
- Bertin 1967/1983, *Semiology of Graphics*: visual variables and the organisation levels each supports.
- Healey and Enns 2012, *IEEE TVCG* 18(7): preattentive features, change blindness.
- Kim and Heer 2018, *CGF* 37(3), doi:10.1111/cgf.13409; Saket et al. 2019, *IEEE TVCG* 25(7): channel effectiveness depends on task and data; rankings are defaults.
- Franconeri, Padilla, Shah, Zacks and Hullman 2021, "The Science of Visual Data Communication: What Works", *PSPI* 22(3), doi:10.1177/15291006211051956: the main evidence synthesis (plot raw data first, illusions, direct labels, conventions, lay uncertainty, risk framing).

## 3. Integrity
- Tufte 1983, *The Visual Display of Quantitative Information*: lie factor, data-ink, chartjunk.
- Correll, Bertini and Franconeri 2020, "Truncating the Y-Axis: Threat or Menace?", *CHI*, doi:10.1145/3313831.3376222: truncation exaggerates effects even when marked.
- Pandey et al. 2015, *CHI*, doi:10.1145/2702123.2702608; Yang et al. 2021, *JARMAC* 10(2): deceptive baselines replicate.
- Witt 2019, *Meta-Psychology* 3: axis of mean +/- 0.75 SD when the full scale is not meaningful (non-bar charts).
- Rho et al. 2024, *CogSci* 46: dual-axis, inverted-axis and irregular-interval charts most misleading. Counter-view: Brath et al. 2020, IEEE IV (case study for expert dual-axis use).
- Skau and Kosara 2016, *CGF* 35(3), doi:10.1111/cgf.12888; Kosara and Skau 2016, *EuroVis short*: pies read by arc and area, not angle; exploded and distorted pies add error.
- Bateman et al. 2010, "Useful junk?", *CHI*, doi:10.1145/1753326.1753716; Haroz, Kosara and Franconeri 2015, *CHI*: data-related embellishment can aid memory; unrelated imagery distracts.

## 4. Colour
- Borland and Taylor 2007, *IEEE CG&A* 27(2), doi:10.1109/MCG.2007.323435: rainbow colour map considered harmful.
- Liu and Heer 2018, *CHI*, doi:10.1145/3173574.3174172: viridis consistently low error. Crameri et al. 2020, *Nature Communications* 11:5444: scientific colour maps.
- Reda et al. 2018, *CHI*, doi:10.1145/3173574.3173846: rainbow best for value lookup on continuous maps (the documented exception).
- Szafir 2018, *IEEE TVCG* 24(1), doi:10.1109/TVCG.2017.2744359: colour discriminability falls with mark size.
- Okabe and Ito palette (via Wilke); viridis (van der Walt and Smith, matplotlib 2.0 default); ColorBrewer colour-blind flags (colorbrewer2.org).

## 5. Titles and memory
- Borkin et al. 2013, *IEEE TVCG* 19(12), doi:10.1109/TVCG.2013.234; Borkin et al. 2016, *IEEE TVCG* 22(1), doi:10.1109/TVCG.2015.2467732: titles and text that convey the message, and redundancy, improve recall. Memorability is not accuracy.
- Kong, Liu and Karahalios 2018, *CHI*, doi:10.1145/3173574.3174012; 2019, *CHI*, doi:10.1145/3290605.3300576: slanted titles change the perceived message; recall follows the title.

## 6. Uncertainty
- Padilla, Kay and Hullman 2021, "Uncertainty visualization", *Wiley StatsRef*: frequency framing, deterministic construal error, boundaries create categories.
- Hullman, Resnick and Adar 2015, *PLOS ONE* 10(11): hypothetical outcome plots beat error bars and violins for comparisons.
- Kay et al. 2016, *CHI*, doi:10.1145/2858036.2858558; Fernandes et al. 2018, *CHI*: quantile dot plots improve estimates and decisions.
- Belia et al. 2005, *Psychological Methods* 10(4): researchers misread CIs and SE bars.
- Correll and Gleicher 2014, "Error bars considered harmful", *IEEE TVCG* 20(12): within-the-bar bias.

## 7. Frameworks
- Shneiderman 1996, "The eyes have it", IEEE VL: overview first, zoom and filter, details on demand (heuristic, not experiment).
- Cairo 2016, *The Truthful Art*: truthful, functional, beautiful, insightful, enlightening. Cairo 2019, *How Charts Lie*: five ways charts mislead.

## 8. Accessibility and equity
- WCAG 2.2 Understanding pages (w3.org/WAI/WCAG22/Understanding): 1.1.1, 1.3.1, 1.4.1, 1.4.3, 1.4.10, 1.4.11, 2.1.1, 2.5.8; complex images tutorial (w3.org/WAI/tutorials/images/complex).
- Chartability (Elavsky), github.com/Chartability/POUR-CAF: 50 heuristics, 14 critical.
- Cesal, "Writing alt text for data visualization", Nightingale: the alt-text formula.
- Datawrapper accessibility and alt-text academy articles; Highcharts accessibility guidelines and module docs; Penn State charts accessibility page.
- Schwabish and Feng 2021, Urban Institute "Do No Harm Guide: Applying Equity Awareness in Data Visualization"; summarised in SSIR "Are your data visualizations racist?" and PolicyViz.
- Royal Statistical Society 2024 guide to statistics on social media: n, absolute vs relative, time windows.
- data.europa.eu data visualisation guide: normalising maps, responsive charts.

## 9. Known gaps
- The full Do No Harm PDF could not be fetched (403); its rules here come from the authors' SSIR article and summaries.
- No controlled study isolates two y-axes alone apart from Rho et al. 2024 (78 students). Isenberg et al. 2011 is about focus+context dual-scale charts, not two y-axes; do not cite it for that.
- Banking to 45 degrees is Cleveland's heuristic, not stated by the practitioner guides above.
- Mackinlay's and Bertin's full ranking tables were checked only at the top of each list.
