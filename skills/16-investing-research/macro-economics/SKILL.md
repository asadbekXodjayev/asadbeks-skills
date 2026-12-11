---
name: macro-economics
description: Reads the economic and market backdrop for stock investing from dated sources - interest rates, the yield curve, credit spreads, volatility, index trends, and how hot the IPO market is running. Use when the user asks about market conditions, interest rates, inflation, recession risk, the Fed, whether now is a good time for IPOs or stocks, or what the economy means for a portfolio. It reports levels and changes with sources and never forecasts.
---

# macro-economics

Mode: guided for the reading; strict for the output shape and the no-forecast rule.

If the request also asks what to buy or how to split money, start with `invest-desk`; this skill is its BACKDROP stage.

## Steps
- [ ] 1. Rates, credit, volatility, indexes:
  `python -I "$HOME/.claude/skills/market-data/scripts/fred.py" --preset ipo-window`
  Other FRED series by id, for example `CPIAUCSL` (consumer prices) or `UNRATE` (unemployment): `fred.py CPIAUCSL UNRATE`.
- [ ] 2. IPO-market temperature. List the IPOs of the last three months: `ipo_calendar.py --from <YYYY-MM three months back> --to <this month> --exclude-spac --min-deal 25`. Then `prices.py --batch "T1:offer,T2:offer,..."` and average the "First day vs offer" column (calc). Report the average, the number of deals, and how many closed their first day below the offer.
- [ ] 3. Write the output in the shape below.

## How to read it
- Compare each level with its own 12-month range and its change over 1, 3 and 12 months. Say "higher than a year ago by 0.84 points", not "high".
- The one backdrop rule with evidence behind it: years in which IPOs averaged over 30% on their first day were followed by 3-year returns of -29.5% to -60.1% for that year's IPOs (`ipo-research` E10). If the step-2 average is 28% or more, write "the IPO market is running hot" and add that the screen should count every UNKNOWN as a FAIL.
- Rising yields, wider credit spreads and higher volatility have tended to go with fewer and smaller IPOs. This is a general observation, not a measured rule: label it `(est.)` if you use it.
- Nothing in this data predicts what one stock will do. Say so when the user asks "is now a good time".
- An investor whose home currency differs from the holdings' currency carries exchange-rate risk that these series do not show. Say it once and point to the home central bank's published rate.

## Never
- Never forecast: no "rates will fall", no "the market will recover". Use "if ... then ..." tied to a number.
- Never call a level good or bad for stocks without the evidence row that says so.
- Never leave out the observation date: FRED daily series lag by a day or two, and index levels move.

## Output shape
```
Backdrop as of <date>
All figures in this table are from [S#] ... [S#].
| Series | What it is | Latest | Observation date | vs 1 month | vs 3 months | vs 12 months | 12-month range |
IPO market: <n> deals of $25M or more in the last three months [S#]; average first day <x%> (calc); <k> closed below the offer (calc).
What it means for the plan:
- <one line tied to a number and, where one exists, an evidence row>   (3–5 lines, each number marked)
Not checked: <what this did not cover, for example the home currency>
Sources: <lines in the market-data format, one per FRED series used>
```
