# Diligence: one company, from prospectus to card

Contents: Steps · Where to read · Red flags · Card · Credits

Mode: strict. One company per pass. Commands are `market-data` scripts: `python -I "$HOME/.claude/skills/market-data/scripts/<script>" <arguments>`.

## Steps
- [ ] 1. `edgar.py find "<ticker or name>"`. Use the CIK from here on.
- [ ] 2. `edgar.py filings <CIK> --ipo`. Note the dates of the first S-1 or F-1, each amendment, the 424B4, the first 10-Q or 6-K, and any Form 4 or 144.
- [ ] 3. `edgar.py prospectus <CIK>`. It saves the text and prints section line numbers. If it prints NOT FINAL, price and size can still change: write that on the card.
- [ ] 4. `edgar.py flags <CIK>`. Each hit is a place to read, not a finding.
- [ ] 5. Read the sections in "Where to read" with the Read tool, 120 lines at a time. When a section shows several line numbers, the first is usually the contents page: start from the last one. Read the passage behind every flag hit you rely on, and cite its place as `[S# L<line>]`, where S# is the prospectus.
- [ ] 6. What happened after the prospectus: `edgar.py filings <CIK> --since <prospectus date>`. Open every 8-K or 6-K with `edgar.py text <CIK> --accession <its URL from that list>`. The command lists the filing's documents: results and other numbers are usually in exhibit 99.1, which `--doc <name>` saves as text. The closing announcement says whether the over-allotment option was exercised: if it was, the deal size and the share count on the card are the larger ones.
- [ ] 7. Numbers after listing: `edgar.py facts <CIK>`. If it says there are none yet, the prospectus is the source. Where it says a quarter is not comparable (periods of different length), follow `screen.md`, criterion 1.
- [ ] 8. Holders and tape: `edgar.py insiders <CIK> --since <first trading day> --details 40`, `prices.py <TICKER> --ipo-price <offer>`, `halts.py --symbol <TICKER> --since <first trading day>` (it reaches 400 days back; a long window takes minutes on a first run, and a run that is cut off can be started again). If the insiders output says it read only part of the Form 4s, raise `--details` (up to 100) or say so on the card. Quote its other limits too: where the filing list starts, and how many forms were about other issuers' shares and left out. If the halts output names days that failed to load, run it again or say so.
- [ ] 9. Lock-up dates: `key-dates.md`.
- [ ] 10. Run the `manipulation-watch` checklist on the company and keep its verdict block.
- [ ] 11. Fill the red-flag table. Every row is "clear", "flag", "not checked" or, where the row's test does not apply to this company, "not applicable", with `[S# L<line>]` or the filing's `[S#]` behind it. A row you did not read is "not checked", never "clear".
- [ ] 12. Write the card.

## Where to read
| Section (name in the `prospectus` output) | Take from it |
|---|---|
| Cover: first 60 lines | Price; shares sold by the company and by selling holders; over-allotment; underwriters in order (lead-left first); exchange, ticker, prospectus date |
| The offering | Shares outstanding after the offering (the base for every per-share figure); use of proceeds; directed shares; concurrent private placement; share classes and votes |
| Prospectus summary, summary financial data | Revenue, operating income, net income for the last 2–3 years and interim periods; the key metrics management shows investors |
| Risk factors: first 150 lines | The company puts the most material first. Note what is specific: a named customer, a regulator, going concern, a material weakness |
| Use of proceeds | Named projects with amounts, against "general corporate purposes"; repayment of debt owed to insiders or sponsors; how long the company says the cash lasts |
| Capitalization, Dilution | Cash and debt after the offering; what existing holders paid per share against new investors |
| MD&A | What drove growth; margin trend over three years; customer concentration; the liquidity paragraph |
| Principal and selling holders | Who sells, how much, their stake before and after; any officer or director selling |
| Related-party transactions | Loans, leases, sales or purchases with insiders' entities and their size against revenue; who the buyers in any concurrent placement are |
| Shares eligible for future sale, Underwriting | Lock-up length, who is bound, share of stock locked, release terms; stabilisation wording |
| Experts, Auditor report | Auditor's name; a going-concern paragraph; a change of accountants |
| Description of share capital | Share classes, votes per share, anti-takeover terms; warrants, options and other claims on new shares |

## Red flags
"Kill" removes the company from any shortlist. "Warn" goes on the card and into the bear case. Lines marked (convention) are screening thresholds, not evidence; E-numbers are in `evidence.md`.

| # | Item | Flag when | Level |
|---|---|---|---|
| 1 | Insider or VC selling | Selling holders supply over 30% of the shares offered (convention). Any officer or director sells in the IPO (E17). After listing: sales coded S by officers or directors, or 3 or more Form 144 notices | warn |
| 2 | Lock-up expiry | First sale day within 45 days; over half of shares outstanding unlock at once (convention); any early-release term (E13) | warn |
| 3 | Tiny float | Float worth under $25M (E11) | kill |
| 3b | Thin float | Float under 10% of shares outstanding (E16) | warn |
| 4 | Price and promotion | The `manipulation-watch` verdict: "avoid" | kill |
| 4b | Price and promotion | The `manipulation-watch` verdict: "caution" | warn |
| 5 | Going concern | "Substantial doubt" in the auditor's report, the notes or the risk factors (E14) | kill |
| 6 | Related parties | Related-party sales or purchases over 10% of revenue or costs (convention); loans to insiders; proceeds repay debt owed to insiders or sponsors | warn; kill if most proceeds go to related parties |
| 7 | Auditor | Auditor changed in the last two fiscal years; a material weakness; a PCAOB or SEC sanction that names this audit, its partner or office, or a firm outside the large networks (search the firm's name with "PCAOB order" and with "SEC"); an auditor outside the large networks (Deloitte, EY, KPMG, PwC, BDO, Grant Thornton, RSM, Crowe, Baker Tilly, Forvis Mazars) for a deal over $100M (convention, E14). A sanction on a large network that does not concern this audit is context for the card, not a flag: every large network has some | warn |
| 8 | Deal type | Best-efforts, no minimum, units, or warrants attached to the shares | kill |
| 9 | Trading halt | Any regulatory halt (T12, H10, H11, H4, H9) or SEC trading suspension | kill |
| 10 | Structure | A variable interest entity, or an offshore holding company over operations in China: read `markets.md` | warn |
| 11 | Customer concentration | One customer over 25% of revenue, or the ten largest over 60% (convention) | warn |
| 12 | Margin ramp | Margins rose in each of the three years into the IPO: look for stretched payables, capitalised costs, one-off gains, an auditor change in those years | warn |
| 13 | Earnings quality | For a profitable company: operating cash flow under 0.8 of net income over three years, or receivables growing over 1.3 times as fast as revenue (convention). A loss-making company is "not applicable": its cash burn belongs under Biggest risk | warn |
| 14 | Overhang | Warrants, convertibles, pre-funded warrants, an equity line, or milestone payments payable in shares | warn |
| 15 | Use of proceeds | No named use beyond "general corporate purposes"; all shares sold by holders, so the company raises nothing | warn |

Float = shares sold in the offering, including any exercised over-allotment, minus shares bought in it by insiders and their funds (Form 4 code P at the offer price), times the price. Insiders' shares are not free to trade. That is the float at listing. Each later event that frees shares (lock-up expiry, a split-off or exchange offer, a secondary sale) changes it: give the float at listing, then the event, its date and its source, and judge rows 3 and 3b at listing and again after the latest such event.
Dual-class shares and "controlled company" status go on the card as facts, not as flags: on average they were not a penalty (E17).
Buying in the offering by existing investors is one demand signal at most. Say what they paid in earlier rounds (Dilution section) and whether the prospectus warns against relying on it.

## Card
Every number carries its mark after it, and a mark covers only the numbers before it in its own clause: after a semicolon, a middle dot or a full stop, mark again. A threshold of this desk ("the $100M scale gate") carries `(rule)`. The six bold labels are checked by the report lint; keep them exactly.

```
### <n>. <Company> (<TICKER>)
Listing: <exchange>, first traded <date> [S#] at an offer price of <price> [S#]; prospectus dated <date> [S#].
Price: <close> on <date> [S#]; <+x%> against the offer and <+y%> against the first close (calc).
Size: deal <amount, after any over-allotment> [S#]; <n> shares after the offering [S#]; float <z%> (calc); market value <amount> (calc).
Business: <one plain sentence> [S#].
Numbers: revenue <amount> for the year to <date>, <growth> [S#]; operating margin <x%> [S#]; net income <amount> [S#]; cash <amount> at <date> [S#].
Valuation: <multiple> against a peer median of <multiple>, or against the peer range when there are under four peers (est., from [S#] [S#]).
Peers: <names used>; left out: <names and why>.
Underwriters: <lead-left>, then <others> [S#].
Lock-up: <length>, <share locked> [S#]; first sale day <date> (est., from [S#]); early release: <terms or "none found">.
**Why interesting:** ...
**Bull case:** ...
**Bear case:** ...
**Biggest risk:** ...
**Red flags:** 1 Insider selling: ... · 2 Lock-up: ... · 3 Float: ... · 4 Price and promotion: ... · 5 Going concern: ... · 6 Related parties: ... · 7 Auditor: ... · 8 Deal type: ... · 9 Halt: ... · 10–15: ...
**What would change my view:** ...
```
- In the Red flags line each item reads "clear", "flag: <what>", "not checked" or "not applicable", followed by its place as `[S# L<line>]` or the filing's `[S#]`. Rows 10 to 15 may share one item when all are clear; name each one that is a flag or was not checked.
- Bull case and bear case: the two or three facts each rests on, a mechanism, and one number. Give the bear case the same care as the bull case.
- "What would change my view" names observable events: a number in a filing, a date, a halt, a sale by a named holder.
- If the company fails a gate of `screen.md`, say so in plain words in the first line of "Why interesting", for example "Fails the scale gate: no revenue."

## Credits
Flags 11–15 and the "who is selling and why" reading adapt ideas from alirezarezvani/claude-skills (MIT, Copyright (c) 2025 Alireza Rezvani), OctagonAI/skills (MIT, Copyright (c) 2026 OctagonAI) and ipoguru/ipo-analysis-skills (MIT, Copyright (c) 2026 IPO Guru). The wording and the US mapping are this skill's.
