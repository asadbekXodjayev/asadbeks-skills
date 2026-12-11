# Markets: foreign issuers in the US, Hong Kong, and access to the offer price

Contents: Foreign issuer listing in the US · Small-IPO listing rules · Hong Kong · Getting shares at the offer price · Direct listings and SPAC mergers

Mode: guided. Facts checked 2026-11-29; listing rules changed several times in 2025–2026, so re-check a rule before relying on it if that date is more than six months old.

## Foreign issuer listing in the US
The IPO document is the F-1, not the S-1. After listing the company files a 20-F once a year (within four months of year-end) and 6-Ks for news. There are no quarterly 10-Qs, so interim numbers come from 6-K press releases. Checks to make in the prospectus:
1. Holding structure. A Cayman or British Virgin Islands holding company over operating subsidiaries elsewhere is common. If the business is in China, find whether shareholders own the operating companies or only hold contracts with a variable interest entity (VIE). Read the VIE risk factor and the organisation chart.
2. ADS ratio. The cover says how many shares one American depositary share stands for. Per-ADS and per-share figures differ by that ratio.
3. Controlled company. One holder with over 50% of the votes lets the company skip US board-independence rules.
4. China-specific. The CSRC filing under the Trial Measures (in force 2023-03-31); the Holding Foreign Companies Accountable Act risk factor (a trading ban after two straight years without PCAOB inspection of the auditor).
5. Insider filings. Officers and directors of foreign private issuers have filed Forms 3 and 4 only since 2026-03-18. Issuers from Canada, Chile, the EEA, Korea, Switzerland and the UK can be exempt, and holders of 10% are not covered.
Sources: https://www.sec.gov/divisions/corpfin/internatl/foreign-private-issuers-overview.shtml; https://www.sec.gov/hfcaa; https://www.sec.gov/rules-regulations/2026/02/34-104903

## Small-IPO listing rules (why the size floor exists)
- Nasdaq: at least $15M of unrestricted publicly held shares, counted from the IPO proceeds only (operative 2026-01-17). It may refuse a listing it judges prone to manipulation (2025-12-19). Minimum price $4 on the Capital Market (about 2026-10-30).
- Nasdaq, companies based in China, Hong Kong or Macau: at least $25M of gross proceeds in a firm-commitment IPO (operative 2026-06-14).
- NYSE American: $15M unrestricted float and $4 minimum price (approved 2026-03-27).
- A $5M market-value floor at Nasdaq was approved in July 2026 and then stayed; do not treat it as in force.
Sources: https://www.sec.gov/rules-regulations/self-regulatory-organization-rulemaking/sr-nasdaq-2025-068; https://www.sec.gov/rules-regulations/self-regulatory-organization-rulemaking/sr-nasdaq-2025-069; https://www.sec.gov/rules-regulations/self-regulatory-organization-rulemaking/sr-nyseamer-2026-02

## Hong Kong
The scripts do not read Hong Kong filings. `prices.py 0700.HK` works for prices. Fetch documents from HKEX:
- Prospectuses and allotment results: https://www2.hkexnews.hk/New-Listings/New-Listing-Information/Main-Board?sc_lang=en
- Application proofs (companies in the queue): https://www1.hkexnews.hk/app/appindex.html
- New-listing report spreadsheet: https://www2.hkexnews.hk/-/media/HKEXnews/Homepage/New-Listings/New-Listing-Information/New-Listing-Report/Main/NLR2026_Eng.xlsx (change the year in the name)
How a Hong Kong IPO differs:
- Two tranches: a public offer for retail and an international placing. Since 2025-08-04 an issuer chooses Mechanism A (public tranche starts at 5% and grows to 15%, 25% or 35% when subscribed 15, 50 or 100 times) or Mechanism B (a fixed 10–60%, no clawback).
- Cornerstone investors commit before pricing and are locked up for six months from the first dealing day: `python -I "$HOME/.claude/skills/ipo-research/scripts/lockup.py" --anchor <first dealing day> --months 6`. The script's holiday calendar is the US one: for Hong Kong check the date against the HKEX calendar.
- Controlling shareholders cannot sell for six months, and for the next six cannot sell down to lose control (Listing Rule 10.07).
- A grey market runs on brokers' own systems the afternoon before listing. It is thin; do not treat its price as a forecast.
- Chapter 18A (biotech) and 18C (specialist technology) admit companies with no revenue or profit. They fail the Scale gate unless revenue is $100M or more.
- HKEX dates are written day/month/year.
- The securities regulator publishes "high shareholding concentration" notices naming stocks where a few holders own most of the float: https://www.sfc.hk/en/News-and-announcements/High-shareholding-concentration-announcements. A name on that list is a manipulation warning.
Sources: https://www.hkex.com.hk/-/media/HKEX-Market/News/Market-Consultations/2016-Present/December-2024-Optimise-IPO-Price/Conclusions-Aug-2025/cp202412cc.pdf; https://en-rules.hkex.com.hk/rulebook/1007-0

## Getting shares at the offer price
Institutions receive most IPO shares, and more of the underpriced deals (`evidence.md` E19). Whether an individual can buy at the offer price depends on the broker and the country of residence. As read on the brokers' pages on 2026-11-29; confirm with the investor's own broker before relying on any line:
- Fidelity: $25,000 of qualifying assets; selling within 15 days brings a 180-day bar.
- Schwab: $50,000 account value.
- Robinhood: no minimum; selling within 30 days can block access for 60 days.
- Webull: $100 minimum order. Moomoo US: by declaration, no stated flipping rule.
- Interactive Brokers: US IPOs only for accounts at its US entity held by US legal residents.
- Tiger's Hong Kong entity: US IPOs for professional investors only.
- Freedom24: reported to offer IPO allocations with a 93-day lock-up on the shares; this could not be confirmed on its own pages.
Record the answer in the profile as "IPO access: offer price via <broker>, <conditions>" or "IPO access: aftermarket only". A broker's own lock-up on allocated shares is a cost: the investor cannot sell during the weeks when lock-up-free holders can.

## Direct listings and SPAC mergers
- Direct listing: no underwriters, no offer price, no underwriter lock-up, and it is absent from the calendar's priced list. The first trade sets the price.
- SPAC merger: check the cash that actually arrived after redemptions (in an 8-K), the sponsor's free shares (about 20% of the SPAC), warrants, the private placement and earn-outs. Ignore the projections in the merger presentation. SPAC units themselves are excluded from every screen.
