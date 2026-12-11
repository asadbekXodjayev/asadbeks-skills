# Report template

Contents: Rules · Template · Shorter layouts · Lint rules in brief · What the lint cannot see

## Rules
- Keep the headings exactly: the lint looks for them. A heading may be numbered ("## 1. Base rates"); no heading may appear twice. Optional sections are marked; leave one out rather than leaving it empty.
- Every number carries a mark, and dates are numbers too:
  `[S#]` a sourced fact · `(est.)` your estimate, with its basis inside the brackets · `(calc)` arithmetic from stated inputs · `(input)` from the investor's profile · `(rule)` a threshold or assumption of this desk itself (a screen threshold, a peer rule, a stress shock).
- Put the mark after the number. A mark covers the numbers before it in its own clause and nothing after it. After a semicolon, a middle dot or a full stop, mark again.
- Write the marks exactly: lower case, `(est.` with its full stop, and `(calc`, `(input`, `(rule` followed by `)`, `,`, `.`, `:` or `;`. A bracket that only looks like a mark ("(Rule of 40 score: 62)", "(input costs rose)", "(EST)") is not one, and nor is a bracket you leave unclosed.
- Forms of the source mark: `[S3]`, several sources `[S3, S4]`, a range `[S2-S4]`, a line of the saved prospectus text `[S1 L3203]`. Every `[S#]` is defined once under Sources with a URL that opens and a retrieval date, and at least one source must be defined.
- Numbers are checked everywhere: the lines above the first section, headings, table headers, every table cell, list items. The exceptions are listed under "Lint rules in brief".
- A table pasted whole from one script may be sourced by one line directly above it: "All figures in this table are from [S#]." One line covers one table. Tables under a title that holds "shortlist", "rejected", "screen" or "comparison" need a mark in every cell.
- A shortlist has at most 5 rows, and each row has its company block under Company notes. With fewer rows, say how many passed. With none, write "No company passed the screen." (and not that sentence above a table that has rows).
- No guarantee or hype wording anywhere, the lines under Sources included: not "guaranteed", "risk-free", "zero risk", "no risk in buying", "sure thing", "will double", "bound to rise", "can't lose", "can't miss", "a must-buy". "No doubt it is ..." does not make such wording safe. Words quoted from a promoter go inside double quotation marks.
- "Data gaps" lists numbers you looked for and could not source. "Not checked" lists checks you did not run and companies, markets or pages you left out. Each needs at least one line.

## Template
```
# IPO research: <scope, for example "US listings, last 12 months and next 60 days">

As of: <YYYY-MM-DD>
Profile used: <risk tolerance>, <horizon>, markets <list>, IPO access <offer price via ... | aftermarket only> (input)
Research, not financial advice. No guarantees: any pick can lose most of its value.
Legend: [S#] sourced fact · (est.) my estimate with its basis · (calc) arithmetic from stated inputs · (input) from your profile · (rule) this desk's own threshold or assumption · n/a not found

## Base rates
- <the finding that fits these companies most closely, with its number> [S#]     (2–4 lines from ipo-research evidence.md)

## Backdrop                                 (optional)
<the macro-economics output>

## Universe
<the counts line, each clause with its mark>
All figures in this table are from [S#] [S#] [S#].
<the candidate rows of the universe table; the full table is in research/<date>-ipo-universe.md>

## Shortlist comparison
Only <N> companies passed the screen.      (this line only when N is under 5)

| # | Company | Ticker / exchange | IPO date and price | Price now | Business | Revenue growth | Profitability | Valuation vs peers | Lead underwriters | Lock-up expiry |
|---|---|---|---|---|---|---|---|---|---|---|

## Company notes
### 1. <Company> (<TICKER>)
<the card from ipo-research diligence.md, including the six bold labels>

## Rejected
| Company | Failed on | Evidence |
|---|---|---|

## Allocation options
<the sizing.py tables and warnings, the pros-and-cons table and the closing line, from portfolio-risk allocation.md>

## Watchlist of key dates
| Date | Company | Event | Basis |
|---|---|---|---|

## Skeptic findings not resolved            (optional: only if any remain)
- <finding> : <why it stands>

## Data gaps
- <each number you could not source, and where you looked>

## Not checked
- <each check you did not run, each market or company you left out, each page that would not open>

## Sources
- [S1] <what> · published <date or n/a> · retrieved <YYYY-MM-DD> · <URL>
- [S2] <Company> 424B4 · filed <date> · retrieved <YYYY-MM-DD> · <URL>
```

## Shorter layouts
- One company (lint `--kind card`): the header lines, Base rates, Company notes with one card, Watchlist of key dates, Data gaps, Not checked, Sources.
- A list only (lint `--kind scan`): the header lines, Universe, Data gaps, Not checked, Sources.

## Lint rules in brief
Run: `python -I "$HOME/.claude/skills/invest-desk/scripts/report_lint.py" <report.md> --kind full|card|scan`. It lists every finding in one pass. Exit 0 means no FAIL; any other exit code means the report has not passed.

It fails a report for: R1 no `As of:` date · R2 no "not financial advice" line · R3 no `Legend:` line · R4 a missing section, or a section title used twice · R5 an `[S#]` that is undefined, defined twice, or has no URL, or no source defined at all · R6 a table number with no mark after it · R7 a number in text or in a heading with no mark after it in its own clause · R8 a company block missing one of the six labels, or a label with no text · R9 guarantee or hype wording · R10 a source with no retrieval date, or retrieved after the as-of date · R11 more than 5 shortlisted, an empty shortlist without "No company passed the screen.", or that sentence above a table with rows · R12 shortlist rows and company blocks that do not match, by count or by name · R14 an empty "Data gaps" or "Not checked".
It warns for: a source retrieved more than 7 days before the as-of date; a source that is never used; a source URL that is still a pattern (`YYYY-MM`, `TICKER`); a short shortlist with no "passed" line.
Limits: a report over 1 MB, a line over 20,000 characters or a table cell over 3,000 characters is refused as too long to check.

Number shapes it sees: digits, percentages, multiples ("9x", "9 times"), money by sign, code or scale word ("$(5) million", "RM45 million", "82m"), dates (ISO and "December 8"), fractions, and the common number words ("eighteen percent"). "12m" followed by "change", "return", "lock-up" and similar means months, not millions, up to 60.

Where a number needs no mark:
- the first `As of:` line, the source lines under Sources, and lines starting "**What would change my view" (thresholds to watch);
- name columns (`#`, Company, Ticker / exchange, Exchange, Industry, CIK, Card): digits in a name are fine, but money, percentages and multiples still need a mark;
- the Status, Failed on, Test, Gate and Criterion columns, which state this desk's own tests;
- a bare year in the title, a heading or a table header ("2025", "November 2026"): it names a period;
- under Data gaps and Not checked, counts and dates are process notes; money, percentages and multiples still need a mark;
- durations ("180 days", "10-year"), capitalised reference names ("Rule 144", "Form 4", "Item 5.02", "Table 16": but not when a quantity follows, as in "Notes 78%"), form names ("10-K"), index names ("S&P 500"), prospectus line references ("L3203"), "as of <date>", file names and links.

## What the lint cannot see
It checks form only. It cannot tell whether a cited number is true or still current, whether an estimate has a sound basis, or whether `(rule)` sits on a real threshold rather than on a fact. It misses numbers written out in words beyond the common ones, and anything placed in the exempt spots above. Those are the skeptic's job: a report that passes the lint has not been checked for truth.
