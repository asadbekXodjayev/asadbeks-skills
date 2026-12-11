# Scan: build the IPO list

Contents: Steps · Universe table · What cannot be done

Mode: strict. Commands are `market-data` scripts; run each as `python -I "$HOME/.claude/skills/market-data/scripts/<script>" <arguments>`.

## Steps
- [ ] 1. Write today's date. "Listed in the last 12 months" means first trading day within 365 days of today. "Upcoming" means on the calendar's upcoming list, or at stage `effective` on EDGAR.
- [ ] 2. Priced deals: `ipo_calendar.py --window 12 --exclude-spac --min-deal 25`. Keep the footer line with the counts (rows, SPACs left out, under the floor, size unknown, months that failed).
- [ ] 3. Upcoming and in registration: `edgar.py new --days 60 --companies-only --stage filed,amending,effective`. Label `effective` rows "upcoming, no date" and `filed` or `amending` rows "in registration".
- [ ] 4. Drop and count: offer price under 5.00; funds, trusts and SPACs the filters missed. Rows with no price or size stay, marked `n/a`.
- [ ] 5. Price pass on every remaining priced deal: `prices.py --batch "T1:offer,T2:offer,..."`, 80 tickers per run. Copy `Collapse` and `Volume spikes` into the "Tape flag" column. A flag does not remove a row; the analyst's manipulation check decides.
- [ ] 6. Fundamentals pass: `edgar.py screen T1,T2,...`, 60 tickers per run. A growth cell with a note such as "(371 vs 364 days)", or "n/a (98 vs 91 days)", means the two periods differ in length: see `screen.md`, criterion 1, before you rank on it.
- [ ] 7. Rows the screen could not fill, at most 15 of them, largest deal first: priced deals that say "no periodic report yet" with a deal of $100M or more, and upcoming or in-registration deals of $100M or more. For each: `edgar.py find <ticker or name>` (or the CIK from step 3), then `edgar.py prospectus <CIK>`, then read from the last line number shown for "Prospectus summary" until you find revenue for the last two fiscal years. Record revenue, growth and net income with the prospectus as the source.
- [ ] 8. Candidates: companies with revenue of $100M or more and growth of 30% or more in the latest fiscal year. If more than 8, keep the 8 with the highest growth and list the ones you cut with their figures.
- [ ] 9. Save the full table to `research/<YYYY-MM-DD>-ipo-universe.md` in the working folder. Put only the counts line, the candidate rows and the cut list in the answer.

## Universe table
One row per deal, newest first. Above the table write: "All figures in this table are from [S#] [S#] [S#]." naming the calendar, the price source and the SEC facts source. A cell taken from somewhere else (a prospectus read in step 7) carries its own `[S#]`.

| Company | Ticker / exchange | First trading day | Offer price | Price now | vs offer | Industry | Revenue, latest year | Growth | Net income | Deal size | Tape flag | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

Status is one of: candidate · cut (over 8 candidates) · no (revenue under the scale floor) · no (growth under the floor) · no (no revenue data) · in registration · upcoming, no date.

The counts line, each clause with its mark, for example: "136 priced deals of $25M or more in the window [S1]; 186 SPACs and 30 smaller deals left out [S1]; 9 companies in registration [S2]; 7 candidates (calc)."

## What cannot be done
Say each of these in the report where it applies; do not work around them.
- Valuation against peers, lead underwriters and lock-up expiry are researched for candidates only. For every other row write "not researched (outside the candidate set)". Filling them for a hundred companies in one run would mean guessing.
- A pricing date exists only for deals on the calendar's upcoming list. A filing date is not a pricing date.
- A deal that has not priced has no price, no first day and no tape: those columns are `n/a`, and the demand criterion of the screen stays UNKNOWN until it prices.
- The scripts cover NYSE and Nasdaq. For Hong Kong or other markets open `markets.md` and say which markets the scan did not cover.
- A company that listed by direct listing or by merging with a SPAC is not in the calendar's priced list.
