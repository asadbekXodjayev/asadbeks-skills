# Screen: from researched candidates to a shortlist of at most 5

Contents: Input · Gates · The five criteria · Ranking · Output

Mode: strict. Every cell is PASS, FAIL or UNKNOWN with the number and its source beside it. UNKNOWN is not PASS. Evidence rows (E-numbers) are in `evidence.md`.

## 0. Input
The screen works from each candidate's card (`diligence.md`) and its valuation (`stock-analysis`, file valuation.md). A candidate without a card cannot be screened: list it under Rejected as "not researched".

## 1. Gates
Any FAIL removes the company. A gate cannot stay UNKNOWN: read the source and decide. If the source cannot be read, the company is not shortlisted and goes under Rejected as "could not verify: <gate>".

| Gate | Test | Why |
|---|---|---|
| Scale | Trailing 12-month revenue of $100M or more | E3 |
| Not a micro deal | Deal of $25M or more and offer price of $5 or more | E11, E12 |
| Firm commitment | The cover page does not say best-efforts or no minimum | No bank commits its own capital to such a deal; Ritter's data leaves them out |
| Going concern | No "substantial doubt" in the auditor's report or the notes | E14 |
| Lead underwriter | Lead-left bookrunner is not one of the lower-tier houses E9 names, and is not a firm with a regulator's final sanction over small-cap IPOs (`manipulation-watch`, its file tactics.md, section 8) | E9 |
| Clean tape | No regulatory halt (T12, H10, H11, H4, H9); `manipulation-watch` verdict is not "avoid" | E11 |

If the investor asks to include companies under the scale or deal-size floor, keep them and write "outside the evidence-backed zone (E3)" in the Scale cell instead of removing them.

## 2. The five criteria
1. **Growth above 30%.** PASS: revenue grew 30% or more in the latest fiscal year, and 30% or more in the latest reported quarter against the same quarter a year earlier when a quarter exists. FAIL: either is under 30%. Say which periods you used. When `edgar.py facts` or `screen` shows "n/a: periods of 98 vs 91 days" for the quarter, the two quarters differ in length and the plain comparison is inflated by the extra week: compare revenue per day instead (revenue divided by the days of its own quarter, both from the same filings) and mark it (calc); if you cannot, that part of the test is UNKNOWN. A year with an extra week keeps its figure with a note: do not PASS on it when removing a week (about 2% of the year) would take it under 30%.
2. **Path to profit.** PASS if either holds: operating income is positive in the latest fiscal year or in each of the last two quarters; or operating margin improved by 5 percentage points or more year on year and cash covers at least 8 quarters of the latest quarterly operating cash outflow. FAIL: operating margin worsened while revenue grew, or cash covers under 4 quarters. Otherwise UNKNOWN. A PASS that rests on two positive quarters while the latest fiscal year shows an operating loss is written "PASS, thin: two quarters against a full-year loss" and ranks behind a full-year PASS. The 5-point, 8-quarter and 4-quarter lines are desk conventions: say so.
3. **Valuation against listed peers.** From the valuation table, on the share count after the offering. PASS: enterprise value to sales is at most 1.5 times the peer median, and price-to-sales is under 20. FAIL: price-to-sales above 40 (E6), or enterprise value to sales above 3 times the peer median. Otherwise UNKNOWN, written as "stretched". With fewer than 4 real peers: UNKNOWN.
4. **Reputable underwriters.** Name the lead-left bookrunner from the prospectus cover (top left of the list). PASS: it is one of the eleven most active lead underwriters named in E9b, or one of the other houses E9b names as ranked 6 or higher. Any other bank: PASS only if you can cite three US IPOs above $100M that it led in the last three years; otherwise UNKNOWN. A bank E9 names as lower tier fails the gate above. Add E9b's caveat in the note: a known bank rules out the worst group and predicts nothing more. The names in E9b are enough for this test. Ritter's rank file is an old-format spreadsheet: a web fetch shows its names without the ranks, so quote a rank only if you read the file itself, and cite the file.
5. **Real demand.** PASS needs two of these, each with its source: priced at or above the midpoint of the last filed range; deal upsized; insiders or named institutions bought in the offering (Form 4 code P at the offer price, or "indicated an interest" or a concurrent private placement in the prospectus); first-day close at or above the offer price; a Schedule 13G or 13D holder who was not a pre-IPO holder. FAIL: priced below the range or downsized; first-day close below the offer (E7); or the only sign of demand is social-media or newsletter attention. Not yet priced: UNKNOWN.

To find the range: `edgar.py filings <CIK> --forms "S-1/A,F-1/A,424B4"`, then `edgar.py prospectus <CIK> --accession <the last amendment's number or URL>` and read its first 60 lines.

In the screen table each figure is followed by its mark. A threshold of this screen quoted beside a result carries `(rule)`.

## 3. Ranking
- Shortlist: no FAIL on any gate or criterion, and at most one UNKNOWN among the five criteria.
- Order: fewer UNKNOWN first; then lower enterprise value to sales divided by growth; then larger revenue.
- Take at most 5. If fewer qualify, shortlist fewer and write "Only N passed the screen."
- If none qualify, write "No company passed the screen." and list the three nearest misses under Rejected with what failed. Do not relax a threshold to fill the list.

## 4. Output
Screen table for every researched candidate, then the Rejected table:

| Company | Scale | Growth | Path to profit | Valuation | Underwriters | Demand | Result |
|---|---|---|---|---|---|---|---|
| Example Corp | PASS $412M [S4] | PASS +41%, +38% [S4] | UNKNOWN margin -6%, +3 pts [S4] | PASS 9.1x vs 8.0x (est., [S3] [S4]) | PASS Goldman Sachs, a most-active lead bank [S6] | PASS priced above range, CEO bought [S4] [S7] | shortlist |

| Company | Failed on | Evidence |
|---|---|---|

The shortlisted companies' cards go into the report unchanged.
