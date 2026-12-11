---
name: manipulation-watch
description: Detects signs that a stock is being manipulated - small-IPO ramp-and-dump, pump-and-dump promotion, chat-group "investment clubs", dilution machines, squeezes - and knows when each tends to happen around an IPO. Use when a stock spikes or collapses without news, when a stock tip arrives through a chat group, social media or a newsletter, when checking a small or low-float IPO, when asked whether a stock is a pump-and-dump or a scam, or about the timing of price support, analyst initiations and lock-up selling. Detection and avoidance only.
---

# manipulation-watch

Mode: strict for the checklist and the verdict; guided for the reading.

If the request is to find what to invest in or to produce a shortlist, start with `invest-desk`; this skill is one of its gates.

## Pick one
| Need | Go to |
|---|---|
| Check one stock for signs of manipulation | Checklist, below |
| How a scheme works and what it looks like from outside | `tactics.md` |
| When things happen around an IPO: price support, initiations, lock-up, index buying | `timing.md` |
| What regulators flagged lately; refresh this skill's picture | `latest.md` |

## Scope
Detection and avoidance only. Do not help plan, time or disguise promotion, coordinated buying, wash trades, spoofing or selling into a pump. Do not help anyone "ride" a suspected pump: the people running it choose the exit, and the buyers they recruited are the exit. If the user describes taking part in a scheme, say plainly what it is and stop.
Never call a stock "safe" or "clean". The scan sees public traces only.

## Checklist (one stock)
Commands are `market-data` scripts: `python -I "$HOME/.claude/skills/market-data/scripts/<script>" <arguments>`.
- [ ] 1. Where did the idea come from? Ask the user if you do not know. An agent that cannot ask writes signal 1 as "not checked" and names it under Not checked, so that the main conversation asks. A chat-group "club", an unsolicited message, a paid newsletter or an influencer naming a time and a price decides the verdict on its own (signal 1).
- [ ] 2. Deal profile from the final prospectus (`edgar.py find`, then `edgar.py prospectus <CIK>`, first 60 lines): deal size, offer price, where the business operates, lead underwriter, firm commitment or best efforts.
- [ ] 3. Tape: `prices.py <TICKER> --ipo-price <offer>`. Note the best run-up, any COLLAPSE line, the volume spikes and their dates, and which sessions the spike test covered.
- [ ] 4. Halts: `halts.py --symbol <TICKER> --since <first trading day>` (up to 400 days back; one request per weekday, so a long window takes minutes on a first run, and a run that is cut off can be started again). If the output names days that failed to load, run it again or list them under Not checked. Then open the SEC suspension list (`latest.md`) and search it for the company name.
- [ ] 5. Filings around each spike date: `edgar.py filings <CIK> --since <30 days before the first spike>`. Look for an 8-K or 6-K that explains the move; a new S-1, F-1, S-3 or 424B5 after a rise; a reverse split.
- [ ] 6. Gatekeepers, for a deal under $100M: the lead underwriter and the auditor (how to check: `tactics.md`, section 8).
- [ ] 7. Apply the verdict rules and write the result in the output shape below.

## Signals
| # | Signal | Step | Weight |
|---|---|---|---|
| 1 | A tip from a chat group or stranger saying what to buy, when and at what price, or asking for trade screenshots; paid-promotion small print | 1 | decisive |
| 2 | A regulatory halt (T12, H10, H11, H4, H9) or an SEC trading suspension | 4 | decisive |
| 3 | Deal of $25M or less (FINRA examined such deals priced $4–$8). A deal under $25M or an offer price under $5 is excluded outright by `ipo-research` | 2 | profile |
| 4 | Small foreign issuer with a boutique lead underwriter ranked under 6 | 2 | profile |
| 5 | A collapse: 50% or more within 3 sessions, not explained by news. The price script already allows for share splits | 3 | strong |
| 6 | A run-up above 100% within 30 sessions with no filing or news to explain it | 3 and 5 | strong |
| 7 | Volume spikes, or 3 or more volatility pauses in one day | 3 and 4 | supporting |
| 8 | A reverse split in the last year; a shelf, at-the-market or resale registration within 30 days after a rise | 5 | supporting |
| 9 | Lead underwriter or auditor with a regulator's final sanction over small-cap deals | 6 | supporting |

## Verdict rules
Apply the first rule that fits.
1. **avoid**: any decisive signal; or two strong signals; or one strong signal with at least one profile signal.
2. **caution**: one strong signal; or two or more signals of the profile and supporting kinds.
3. **no signs found**: anything else. Add: "This does not mean the stock is safe; the scan sees public traces only."
The thresholds in signals 5–8 are screening conventions that point at days to investigate. Signals 1–3 rest on regulators' findings (`tactics.md`).

## Output shape
```
Manipulation check: <Company> (<TICKER>), as of <date>
Verdict: avoid | caution | no signs found
Signals: <number and one line each, with the figure and its [S#]>
Not checked: <what you could not open or did not run, for example promotion in closed chat groups>
Sources: <lines in the market-data format>
```
In the Signals line every figure is followed by its `[S#]`, and a threshold quoted from the table above by `(rule)`; after a semicolon or a full stop, mark again. The block goes into a report as it stands, and the report lint reads it.
An "avoid" verdict removes the company from any shortlist. Do not soften it because the fundamentals look good.
