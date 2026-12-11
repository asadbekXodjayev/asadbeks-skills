# Fundamentals: pull and judge the numbers

Contents: Where the numbers come from · The table · Loss-making companies · Earnings-quality checks · Filings that signal trouble · Credits

Mode: guided. Commands are `market-data` scripts.

## Where the numbers come from
- A company that has filed a 10-Q, 10-K or 20-F: `edgar.py facts <CIK>`. Each row names the form and filing date; cite it.
- A company that has not: `edgar.py prospectus <CIK>`, then read "Prospectus summary" (summary financial data) and "MD&A" at their line numbers. Cite the prospectus.
- Figures the script does not print (segments, customer counts, stock-based compensation): read them in the filing text and cite the filing.
- Foreign private issuers report half-years or by press release (6-K). Say which period you are comparing.

## The table
Fill what the filings give; write `n/a` for the rest. Three fiscal years where available, plus the latest interim period against the same period a year earlier.

| Line | What to show |
|---|---|
| Revenue | Amount, growth year on year, growth in the latest quarter against the same quarter a year earlier |
| Gross margin | Percent, and the change over three years |
| Operating margin | Percent, and the change over three years |
| Net income | Amount |
| Operating cash flow, capital spending | Amounts; free cash flow = the first minus the second (calc) |
| Cash and debt | Latest balance sheet |
| Runway | Cash divided by the latest quarter's operating cash outflow, in quarters (calc). Skip when cash flow is positive |
| Shares | Basic, diluted, and after any offering; growth in the diluted count year on year |
| Stock-based compensation | Percent of revenue |
| Concentration | Largest customer's share of revenue, if disclosed |

Then two sentences: what drove growth, and what moved the margin. Take both from the MD&A, not from inference.

## Loss-making companies
- Software and subscription businesses: revenue growth percent plus free-cash-flow margin percent (the "rule of 40") is the usual shorthand. Show both parts; do not report the sum alone.
- Show gross profit per customer or per unit against the cost to win one, if the filing gives the inputs. If it does not, say the unit economics cannot be checked.
- Count the shares the company still has to issue to reach break-even: cumulative projected cash outflow divided by the current price (est.). Value it on that share count as well as today's.

## Earnings-quality checks
Run these on a company that reports a profit. Each is a screen that tells you where to read, not a verdict.
1. Cash conversion: operating cash flow divided by net income, summed over 3–5 years, should be about 0.8 or more.
2. Receivables growing more than about 1.3 times as fast as revenue for several periods; an allowance for bad debts that shrinks while receivables age; deferred revenue falling while revenue grows.
3. Interest income divided by average cash: a yield far below short-term rates suggests cash that is absent, pledged or trapped abroad.
4. Capital spending divided by depreciation persistently outside about 1.0–1.5.
5. For an acquirer: growth with the last 12 months of deals taken out; goodwill and intangibles above 100% of equity.
6. Compare this year's risk factors and accounting-policy note with last year's. A deleted sentence is the highest-signal change.
Ratios find distortion, not invention: accounts that are made up reconcile by construction. Scores such as Beneish and Altman are screens only and do not apply to banks or insurers.

## Filings that signal trouble
- 8-K Item 4.01: change of auditor. Item 4.02: earlier financial statements can no longer be relied on.
- NT 10-K or NT 10-Q: the report will be late.
- 10-K Item 9A: management's own conclusion on internal controls.
- CORRESP and UPLOAD: letters between the SEC staff and the company about its accounting.
- Form 4 sales by officers shortly before a finance chief leaves.
`edgar.py filings <CIK> --forms "8-K,NT 10-K,NT 10-Q,CORRESP,UPLOAD"` lists them (the quotes are needed: two form names contain a space). To find a phrase across filings: `edgar.py search "<phrase>" --forms 10-K --since <date>`.

## Credits
The earnings-quality checks adapt ideas from alirezarezvani/claude-skills, finance/skills/stock-analysis (MIT, Copyright (c) 2025 Alireza Rezvani). The thresholds are that author's conventions, not tested evidence.
