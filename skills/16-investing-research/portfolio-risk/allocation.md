# Allocation: two or three ways to split the money

Contents: Steps · What the grid is · Pros and cons · The established part · Output

Mode: strict. Evidence rows (E-numbers) are in `ipo-research`, its file evidence.md.

## Steps
- [ ] 1. Read the profile. Count the shortlisted IPO picks that survived diligence: that number is `--ipo-picks`. With no surviving picks it is 0, and the IPO sleeve stays empty.
- [ ] 2. Run the script with the broker's real costs from the profile:
  `python -I "$HOME/.claude/skills/portfolio-risk/scripts/sizing.py" --capital <amount> --risk <level> --horizon <years> --ipo-picks <n> --fee-fixed <per trade> --fee-pct <percent> --min-position <smallest sensible trade> --currency <code>`
- [ ] 3. Paste the inputs line, both tables and the warnings exactly as printed. They already carry their marks: `(calc)` for arithmetic, `(input)` for the investor's figures, `(rule)` for the desk's assumed shocks.
- [ ] 4. Add the pros-and-cons table (rules below).
- [ ] 5. If a warning says fees exceed 1% of a position, or a position is under the minimum: run the script once more with fewer picks and the same sleeve. If the warning is still there with one pick, stop and say that single IPO positions are not practical at this amount and these costs. Do not raise the sleeve to make positions bigger.
- [ ] 6. Close with: all options shown sit inside the stated risk tolerance; they differ in how much of the money is exposed to IPOs; the choice is the investor's.

For a split the investor names themselves: `--ipo-pct <percent> --max-ipo-position <percent>` in place of `--risk`. The script then says when the investor's horizon is one the grid would not allow; repeat that line.

## What the grid is
| Risk tolerance | IPO sleeve, three options | Cap per IPO position | Cap per single established stock |
|---|---|---|---|
| low | 0%, 3%, 5% | 1% | 5% |
| medium | 5%, 10%, 15% | 2%, 2.5%, 3% | 8% |
| high | 10%, 20%, 30% | 3%, 4%, 5% | 10% |

- A horizon under 3 years uses the row one step lower. Under 1 year there is no IPO sleeve.
- The numbers are desk heuristics. The reasoning behind them is evidence: 38.5% of IPOs lost more than half within three years (E2), so each position is sized for a total loss to cost at most 1–5% of the portfolio; and the average IPO lagged the market (E1), so the sleeve is a minority.
- When the cap stops the picks from filling the sleeve, the rest stays in established holdings. Do not concentrate to fill a sleeve.
- Stress rows are assumptions, not forecasts: "Bad year" is established -20% and the IPO sleeve -55%; "Crash" is -50% and -75%. For scale, the IPOs of 2021 returned -49.1% over three years (E10).

## Pros and cons
Write them as a table:

| Option | Pros | Cons |
|---|---|---|

Each row must state, using the script's figures: the money at risk in IPOs; what one pick going to zero costs; the fee drag; and how much of any IPO upside the option keeps. The report lint checks these cells like any other: each figure repeated from the script's tables is followed by `(calc)`, a grid threshold by `(rule)`, and a base rate by its `[S#]`; after a semicolon, mark again. Example cell: "500.00 USD at risk in IPOs (calc); one pick going to zero costs 1.67% of the portfolio (calc)". Add, where true:
- A larger sleeve has not added return on average; it has widened the spread of outcomes (E1, E2).
- With fewer than three picks, the sleeve rests on one or two companies.
- An IPO fund instead of single names removes single-stock risk but has trailed the index: 9.82% a year against 15.33% over ten years (E18). Whether the investor's broker offers such a fund is for the investor to confirm with the broker.

## The established part
- Default: one or two broad, low-cost index funds available at the investor's broker. A broad index fund is exempt from the single-stock cap.
- Individual established stocks: each within the cap in the table, each with its own `stock-analysis` note.
- Do not name a specific fund or stock as "the" choice unless the investor asked for candidates; then give at least two with their costs and sources.
- If the investor's home currency is not the currency of the holdings, say that currency moves add to or subtract from every return, and that this plan does not hedge them.

## Output
Under the heading `## Allocation options`: the inputs line, the options table, the stress table, the warnings, the pros-and-cons table, then the closing line of step 6.
