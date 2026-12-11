# Watchlist, journal and review

Contents: Files · Watchlist format · Journal format · Review routine

Mode: strict for the file formats; guided for the review.

## Files
All in the working folder (the folder that holds the profile):
- `watchlist.md`: companies being followed and their dated events.
- `journal.md`: thesis records, decisions and their reasons, newest first.
- `research/`: dated reports and company cards.
Create a missing file from the formats below. Never overwrite either file wholesale: add or edit rows.

## Watchlist format
```
# Watchlist
Updated: <YYYY-MM-DD>

## Companies
| Company | Ticker | CIK | Status | Offer price / first day | Thesis in one line | Card |
|---|---|---|---|---|---|---|
| Example Corp | EXMP | 2145089 | watching | 17.00 on 2026-11-13 | Payroll software growing 41% with improving margin | research/2026-11-29-EXMP.md |

## Dates
| Date | Company | Event | Basis |
|---|---|---|---|
| 2027-05-12 (est.) | Example Corp | Lock-up expiry, 82% of shares | 180 days from the prospectus date of 2026-11-12; card |
| TBD | Example Corp | Next earnings | Not announced |
```
Status is one of: watching · shortlisted · held · rejected (with the reason in the thesis cell) · closed.
Dates follow `ipo-research`, its file key-dates.md. A date stays `(est.)` until a filing or a company announcement states it.

## Journal format
```
## <YYYY-MM-DD> · <Company> (<TICKER>) · <decision: watch | buy plan | add plan | sell plan | reject | review>
Why: <one or two sentences with the facts and their sources>
What would change this: <observable events>
Record (first entry for a company only):
  Thesis: <one sentence>
  Pillars: 1) <testable claim> 2) ... (3–5)
  Would break it: 1) <observable event> 2) ... (3–5)
  Catalysts: <date or "TBD">: <event> ...
  Exit triggers: <event> -> <action>
```
Later notes on the same company: `<date> · <data point with source> · pillar <n> stronger | weaker | broken · action · conviction high | medium | low`.
The journal records the investor's decisions and plans. Write an entry only for a decision the investor made or asked to record.

## Review routine
Commands are `market-data` scripts: `python -I "$HOME/.claude/skills/market-data/scripts/<script>" <arguments>`.
- When asked "what is coming up": read the watchlist, list the dated events in the next 30 days in date order, and for each say what to check that day. Compare dates with today's date from the system, not from memory.
- On an event date: re-run the part of the card the event touches. Lock-up: `edgar.py insiders <CIK> --since <expiry date> --details 40` and `prices.py <TICKER>` a week later. Earnings: `stock-analysis`, its file thesis.md, section "After an earnings report". Any day: `halts.py --symbol <TICKER> --days 10`.
- Every three months: for each held or shortlisted company, run `prices.py <TICKER>`, `halts.py --symbol <TICKER> --days 90` and `edgar.py filings <CIK> --since <date of the last review>`, and log the result in the journal even if nothing changed.
- Rows marked `(est.)` whose date has passed: confirm what happened and replace the mark with the source.
