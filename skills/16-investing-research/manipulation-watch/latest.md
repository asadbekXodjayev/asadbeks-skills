# Latest: refresh what regulators are flagging

Contents: When to run · Steps · Where to look · Known state

## When to run
Run this before a full research report, when the user asks what is new in stock fraud or manipulation, or when the "Known state" date below is more than three months old. It takes about ten fetches.

## Steps
- [ ] 1. Halts with a regulatory code in the last 30 days: `python -I "$HOME/.claude/skills/market-data/scripts/halts.py" --regulatory --days 30`.
- [ ] 2. Open the SEC trading-suspension list and read every entry dated after the "Known state" date. Note the company, the date and the reason the order gives.
- [ ] 3. Open the SEC investor alerts page and FINRA's investor insights page; read the titles since the "Known state" date and open the ones about stock promotion, impostors, social media or IPOs.
- [ ] 4. Open FINRA's newest monthly disciplinary report and search it for "IPO", "small-cap" and "anti-money laundering".
- [ ] 5. Search the news for: "ramp and dump", "SEC trading suspension", "Nasdaq listing rule". Use only named, dated outlets or the regulators' own pages.
- [ ] 6. Report in this shape, with every item dated and sourced:
```
Manipulation watch, as of <date>
New since <known-state date>: <item, date, source> ...
Tactics that changed: <what, source> or "none found"
Stocks under a regulatory halt or suspension: <ticker, code, date> ...
Not checked: <pages that would not open>
```
- [ ] 7. If you found a tactic or rule change that `tactics.md`, `timing.md` or the "Known state" list does not have, tell the user and offer to update the skill. Do not edit skill files unasked.

## Where to look
| Page | URL | Access when tested |
|---|---|---|
| SEC trading suspensions | https://www.sec.gov/enforcement-litigation/trading-suspensions | opens with a fetch tool; refused plain scripts |
| SEC press releases feed | https://www.sec.gov/news/pressreleases.rss | open |
| SEC and FINRA investor alerts | https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins | open |
| FINRA investor insights | https://www.finra.org/investors/insights | open |
| FINRA regulatory notices | https://www.finra.org/rules-guidance/notices | open |
| FINRA monthly disciplinary reports | https://www.finra.org/rules-guidance/oversight-enforcement/disciplinary-actions | open (PDF) |
| Nasdaq non-compliant companies | https://listingcenter.nasdaq.com/noncompliantcompanylist.aspx | open |
| Nasdaq halts feed | through `halts.py` | open |
| Justice Department press releases feed | https://www.justice.gov/news/rss?type=press_release&m=1 | open, all topics mixed |
| Hong Kong regulator alert list | https://www.sfc.hk/en/alert-list | open |
| Hong Kong high-concentration notices | https://www.sfc.hk/en/News-and-announcements/High-shareholding-concentration-announcements | open |
| NYSE halts, PCAOB, BrokerCheck | browser only | refused automated requests |

## Known state (2026-11-29)
- The SEC had issued 16 trading-suspension orders on small Asia-based issuers between 2025-09-26 and 2026-10-14, each citing social-media recommendations by unknown persons.
- Several of those stocks remained under a Nasdaq T12 halt, one since 2025-10-03.
- FINRA reported ramp-and-dumps happening months after the IPO and repeatedly in one stock, and accounts taken over to place the buy orders.
- Nasdaq could refuse a listing over advisers' ties to earlier problem listings (2025-12-19) and delist after an SEC suspension (approved 2026-06-03). Its $5M market-value floor was approved in July 2026 and then stayed.
- Regulatory halts in the ten days to 2026-11-27: two, both coded H11.
