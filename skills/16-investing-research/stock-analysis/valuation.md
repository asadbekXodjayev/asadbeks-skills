# Valuation: peers, multiples, and what the price assumes

Contents: Steps · Choosing peers · Which multiple · The table · What the price assumes · Credits

Mode: guided, strict on labels. Every multiple is `(est.)` with the sources of its inputs, because you compute it. Evidence rows (E-numbers) are in `ipo-research`, file `evidence.md`.

## Steps
- [ ] 1. Write the peer criteria before looking at any multiple.
- [ ] 2. List 5–8 peers and the companies you excluded, each with a one-line reason.
- [ ] 3. For the subject and each peer: price and date (`prices.py`), revenue for the last twelve months and its growth (`edgar.py facts <CIK>`), diluted shares and debt from the balance sheet of the newest 10-Q or 10-K. `facts` prints cash but no debt line, because companies tag debt in different ways: open the filing with `edgar.py text <CIK> --accession <its URL from the filings list>` and cite it.
- [ ] 4. Compute the multiples, the median and the quartiles.
- [ ] 5. Write the "What the price assumes" sentence.
- [ ] 6. If the IPO screen sent you here, apply its valuation test and say PASS, FAIL or UNKNOWN: PASS when enterprise value to sales is at most 1.5 times the peer median and price-to-sales is under 20; FAIL when price-to-sales is above 40, or enterprise value to sales is above 3 times the peer median; otherwise UNKNOWN ("stretched"); with fewer than 4 real peers, UNKNOWN. Otherwise give the plain comparison.

## Choosing peers
- A peer matches on end market, on its place in the value chain, and on capital intensity. Failing any of those three excludes it. Geography, size and accounting framework are secondary.
- Keep revenue within about 10 times of the subject's, smallest to largest.
- Where to find names: "Competition" in the subject's 10-K or prospectus; rivals the company names in its MD&A or risk factors. The peers a prospectus or a banker presents flatter the issuer; industry codes are self-selected.
- With fewer than 4 real peers, say so, give a range instead of a median, and return UNKNOWN to any pass-or-fail test.
- Remove each peer in turn: if dropping one moves the median by more than about 15%, say which one and show both medians.
- Never blend multiples from different stock markets into one median.

## Which multiple
| Company | Use | Never |
|---|---|---|
| Loss-making, growing | Enterprise value to sales; the same divided by growth; enterprise value to gross profit when gross margins differ widely | Enterprise value to EBITDA, or price to earnings, when the denominator is negative |
| Profitable | Enterprise value to EBITDA, price to earnings, free-cash-flow yield | A multiple of adjusted profit you cannot rebuild from the filing |
| Bank or insurer | Price to book, return on equity | Sales multiples |

- Enterprise value = diluted shares times price, plus debt, minus cash (calc). At an IPO use the share count after the offering and any exercised over-allotment, and both ends of the price range if it is not yet priced.
- Price-to-sales = diluted shares times price, divided by revenue of the last 12 months (calc). Show it for the subject beside enterprise value to sales: the evidence row E6 is stated in price-to-sales.
- Use medians and quartiles, not means. A value more than twice the next-highest is an outlier: show it and leave it out of the median.
- Price-to-sales above 40 after listing has been followed by returns 58.5 points behind the market over three years; under 5, about level (E6). The median IPO was priced 14–50% above its peers (E21).

## The table
| Company | Price (date) | Market value | Enterprise value | Revenue, last 12 months | Growth | Gross margin | EV / sales | EV / sales ÷ growth |
|---|---|---|---|---|---|---|---|---|
| Subject | 27.50 (2026-11-27) [S3] | 2.9bn (calc) | 2.6bn (calc) | 286M [S4] | +41% [S4] | 78% [S4] | 9.1x (est.) | 0.22 (est.) |
| Peer A | ... | | | | | | | |
| Median of peers | | | | | | | 8.0x (est.) | 0.27 (est.) |
| Quartiles of peers | | | | | | | 6.1x–11.4x (est.) | |

Under the table: the excluded companies with reasons, and any input where two sources differed by more than 10%. Keep the price date inside each cell as shown: a date in the header row needs its own `[S#]`. A peer rule you quote ("revenue within 10 times") carries `(rule)`.

## What the price assumes
One sentence, marked `(est.)` after each part that holds a number.
- Subject above the peer median: the revenue growth and margin it must deliver for today's multiple to fall to the peer median within three years at an unchanged price. Example: "At 9.1x sales against a peer median of 8.0x, the price assumes revenue grows about 30% a year for three years while the multiple holds (est.); at 20% growth the multiple would have to stay above the peers' top quartile (est.)."
- Subject below the peer median: what the discount implies, that is the shortfall in growth or margin against peers that would justify it, and what would have to change for the gap to close. Example: "At 1.6x sales against a peer range of 1.4x to 6.2x, the price assumes growth stays near 10% and margins do not catch up with the peers (est.)."

## Credits
The peer-selection rules adapt ideas from alirezarezvani/claude-skills, finance/skills/stock-analysis (MIT, Copyright (c) 2025 Alireza Rezvani); the multiple-selection and outlier rules from anthropics/financial-services, comps-analysis (Apache License 2.0). The wording and thresholds here are this skill's.
