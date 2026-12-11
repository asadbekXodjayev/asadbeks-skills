---
name: stock-analysis
description: Analyses a listed company's fundamentals and valuation - growth, margins, cash burn, dilution, earnings quality, a defensible peer set and peer multiples, bull and bear cases, and a thesis that can be checked later. Use when the user asks to analyse or value a stock, compare it with peers, judge whether it is expensive, review an earnings report, or write or update an investment thesis. Prospectus and lock-up work is in ipo-research; position size is in portfolio-risk.
---

# stock-analysis

Mode: guided for the analysis; strict for labelling. Every number follows the `market-data` rules: it is followed by `[S#]`, `(est.)`, `(calc)` or, for a threshold of the desk, `(rule)`.

If the request is to find what to invest in, or to decide whether or how much to buy, start with `invest-desk`: it adds the investor's profile, the gates and the independent review.

## Pick one
| Task | Open |
|---|---|
| Pull and judge the numbers: growth, margins, cash, dilution, earnings quality | `fundamentals.md` |
| Choose peers and compare multiples; say what the price assumes | `valuation.md` |
| Write the bull case, the bear case and a thesis that can be tested later; review after earnings | `thesis.md` |

## Rules
1. This is analysis, not an instruction to buy or sell. Do not give a price target as a fact. A value range is `(est.)` and shows its inputs.
2. Choose the peers before looking at their multiples, and publish the ones you excluded with the reason.
3. For a loss-making company, unit economics and cash runway come before any multiple.
4. An accounting concern needs two independent signs on the same line item. State the innocent explanation beside it. Never assert fraud.
5. For a company listed under 24 months, compare each reported quarter with the margins and key metrics shown in its prospectus. A shortfall against its own prospectus is the first thing to report.
6. If a figure cannot be sourced, write `n/a` and list it under Data gaps. An aggregator's number without a filing behind it is not a source.

## Output
One section per file you used, in this order: Fundamentals table, Peer table with the median and quartiles and the excluded companies, "What the price assumes" (one sentence), Bull case, Bear case, Biggest risk, What would change my view, Data gaps, Sources.

## Before you answer
- [ ] Peers were chosen before their multiples were looked at, and the excluded ones are listed
- [ ] Every multiple is marked `(est.)` and names the sources of its inputs
- [ ] The bear case has a mechanism and a number, like the bull case
- [ ] Every figure that could not be sourced is under Data gaps
