# Tactics: how the schemes work and what they look like from outside

Contents: 1 Small-IPO ramp-and-dump · 2 Chat-group clubs · 3 Paid promotion and finfluencers · 4 Dilution machines · 5 Squeezes · 6 What cannot be seen from outside · 7 Short reports · 8 Checking underwriters and auditors · 9 What it costs

Each entry is written for recognition: what the public tape, the filings and the promotion look like. Sources were opened on 2026-11-29 unless marked secondary. Criminal cases are allegations until a verdict.

## 1. Small-IPO ramp-and-dump
How it works: most of a tiny IPO is placed, largely through foreign brokers, into nominee accounts the organisers control. With almost no real float, small buying lifts the price. Recruited outsiders are told to place limit orders at rising prices; the organisers' accounts sell into those orders, then the price falls back to the offer price or below.
What you can see: a raise under $25M, usually priced at $4–$8; a business operating in China, Hong Kong or another foreign market with few employees; a boutique underwriter; a climb without filings or news; then one very large down day.
Timing: once it happened in the first days of trading. Regulators now report it "more frequently months after" the IPO, sometimes several times in the same stock, with new shares quietly placed with foreign holders in between. The dump itself can take seconds.
Cases: one Nasdaq stock promoted from 2025-04-15 fell 94% on 2025-06-26, and insiders given over 70 million free shares sold more than $110M. In another, promoted from November 2024 to February 2025 by people posing as US advisers, over $200M was forfeited and the stock was delisted. One underwriter's IPO rose 318% intraday and closed down over 50% on its first day.
What follows: the SEC suspends trading for 10 business days (16 orders between 2025-09-26 and 2026-10-14), then Nasdaq keeps a T12 halt in place. Several of those stocks were still halted more than a year later, so holders could not sell at any price.
Sources: FINRA Regulatory Notice 22-25, 2022-11-17, https://www.finra.org/rules-guidance/notices/22-25; FINRA 2026 oversight report, https://www.finra.org/rules-guidance/guidance/reports/2026-finra-annual-regulatory-oversight-report/manipulative-trading; DOJ 2025-09-12, https://www.justice.gov/opa/pr/co-ceo-chinese-publicly-traded-technology-company-and-financial-advisor-indicted-over-100m; DOJ 2026-02-03, https://www.justice.gov/opa/pr/us-department-justice-announces-compensation-process-victims-chinese-liberal-education; FINRA 2026-10-06, https://www.finra.org/media-center/newsreleases/2026/finra-fines-revere-securities-800000-small-cap-ipo-related-aml-and; SEC suspensions, https://www.sec.gov/enforcement-litigation/trading-suspensions; FINRA targeted exam of IPOs of $25M or less priced $4–$8, 2025-10, https://www.finra.org/rules-guidance/guidance/targeted-examination-letters/small-cap-offerings-oct2025

## 2. Chat-group "investment clubs"
How it works: a social-media advert leads into a WhatsApp or Telegram group run by someone posing as a registered adviser or a well-known investor, sometimes with deepfake video. Members first get a tip on a famous stock, to build trust. After weeks or months they are told to buy a low-priced, thinly traded stock, with the exact time and limit price, and to post screenshots of their orders. Promises of 300–500% and of covering losses appear in the chats. It overlaps with relationship-investment ("pig-butchering") fraud.
What you can see: all of it is in the messages. The instruction to buy at a set time and price, and the request for screenshots, are the organisers checking that their exit orders will be filled.
Sources: FINRA 2025-12-09, https://www.finra.org/investors/insights/investment-group-imposter-scams; FINRA 2026-09-09, https://www.finra.org/investors/insights/anatomy-pump-and-dump; SEC investor alert 2025-12-22, https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-alerts/gateway-to-investment-scams; DOJ 2025-11-14, https://www.justice.gov/opa/pr/hong-kong-businessman-indicted-role-filing-false-sec-investment-adviser-forms-behalf-sham; FBI 2025-07-03, https://www.ic3.gov/PSA/2025/PSA250703

## 3. Paid promotion and finfluencers
How it works: promoters paid in cash or shares flood newsletters, press releases and social media, then sell. Influencers announce a purchase and a price target and sell into their followers' buying without saying so.
What you can see: the stock is promoted more than the company's products; a recent reverse merger or reverse split; insiders hold most of the shares; small print saying the publisher was paid. Any paid promotion is a reason to walk away.
Sources: SEC investor bulletin 2016-10-21, https://www.investor.gov/additional-resources/news-alerts/alerts-bulletins/investor-bulletin-microcap-stock-basics-part-3-3; SEC 2022-12-14, https://www.sec.gov/newsroom/press-releases/2022-221

## 4. Dilution machines
These are legal financing tools that become a machine for selling stock into every rise.
- Reverse split, then an offering. Signs: a proxy authorising a split without cutting authorised shares, then an S-1 or F-1 with pre-funded warrants. A split in the past year, or 250:1 cumulative over two years, leaves the company with no cure period at Nasdaq.
- At-the-market programme. Signs: an effective S-3 or F-3, a 424B5 naming a sales agreement, an 8-K Item 1.01. Sales rise in quarters when the stock does well. To look: `edgar.py search "sales agreement" --forms 424B5 --since <date>`.
- Convertibles and warrants that reset below recent prices. Signs: 8-K Items 1.01 and 3.02, "variable conversion price", a resale S-1 or S-3 for "selling stockholders". The resale registration going effective opens the selling window.
Sources: Federal Register 2025-01-23, https://www.govinfo.gov/content/pkg/FR-2025-01-23/html/2025-01621.htm; Billett, Floros & Garfinkel 2019, https://www.biz.uiowa.edu/faculty/jgarfinkel/pubs/ATM.pdf

## 5. Squeezes
A real short squeeze needs high published short interest in a liquid stock. In January 2021 one stock rose 2,700% in three weeks and fell 86% within eight days; SEC staff found short covering was not the main driver. A "squeeze" announced in a chat group for a stock with a tiny float is section 1 or 2 under another name.
Source: SEC staff report 2021-10-14, https://www.sec.gov/files/staff-report-equity-options-market-struction-conditions-early-2021.pdf

## 6. What cannot be seen from outside
Spoofing, layering, wash trades and marking the close leave no proof an outsider can read. Their traces (large quotes that vanish, bursts of volume with no news, last-minute jumps that reverse the next morning) are supporting signals only. Never name one as a finding.

## 7. Short reports
A report from a short seller is not manipulation in itself. Weigh it: a named author, documents you can check, a disclosed position. The manipulative version publishes, moves the price, and closes the position at once: in one SEC case, 26 recommendations moved prices over 12% on average while the author reversed "immediately".
Source: SEC 2024-07-26, https://www.sec.gov/newsroom/press-releases/2024-89

## 8. Checking underwriters and auditors
- Underwriter: search the firm on https://brokercheck.finra.org (browser only) and in FINRA's monthly disciplinary reports, https://www.finra.org/rules-guidance/oversight-enforcement/disciplinary-actions. Look for anti-money-laundering or supervision failures tied to small-cap IPOs. Final actions seen: an $800,000 fine in October 2026 and a $400,000 fine in March 2025, each on a firm that sold small-cap IPOs. A filed complaint that is not yet decided is an allegation: report it as such.
- Rank: Ritter lists Aegis, Boustead, EF Hutton and Maxim Group among lead underwriters ranked under 6.0; that group's IPOs returned -89.1% against the market over three years (`ipo-research` E9). The rank is a statistic about past deals, not a finding of wrongdoing.
- Auditor: search the firm's name with "PCAOB" and with "SEC". The PCAOB site refuses automated requests; use a browser or a news search. Since 2024 the SEC has permanently suspended one US audit firm with many small listed clients, and the PCAOB has sanctioned others over audits of small Asia-based issuers.
- The SEC's Cross-Border Task Force (2025-09-05) targets exactly these gatekeepers: https://www.sec.gov/newsroom/press-releases/2025-113-sec-announces-formation-cross-border-task-force-combat-fraud

## 9. What it costs
In 470 schemes traced through 110,000 German brokerage accounts, nearly 8% of active retail investors joined at least one and lost nearly 30% on average: https://www.nber.org/papers/w24083
