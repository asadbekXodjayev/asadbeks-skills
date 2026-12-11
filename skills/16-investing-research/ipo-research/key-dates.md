# Key dates: lock-up, quiet period, earnings

Contents: Steps · Reading the lock-up wording · Other dates · Watchlist rows · Sources

Mode: strict. Every date is `(est.)` unless a filing or a company announcement states the date itself.

## Steps
- [ ] 1. Find the anchor. US listing: the date printed on the final prospectus cover ("The date of this prospectus is ..."). It is not the first trading day that Nasdaq's calendar shows, and not the 424B4 filing date, which is one or two business days later. Hong Kong listing: the first dealing day.
- [ ] 2. Run `python -I "$HOME/.claude/skills/ipo-research/scripts/lockup.py" --anchor <YYYY-MM-DD>`. Add `--days <N>` if the prospectus states another length, or `--months 6` for a Hong Kong listing.
- [ ] 3. Read the wording: `edgar.py flags <CIK>` lists the strongest "Lock-up terms" lines first; then read "Shares eligible for future sale" and "Underwriting" at their line numbers.
- [ ] 4. Record four things: the length; who is bound and what share of the stock that is, after any exercised over-allotment; every early-release term; which underwriters may waive it.
- [ ] 5. If there is an early-release term, the 180-day date is the latest possible date. Work out the earliest possible date too and give both.

## Reading the lock-up wording
A lock-up is a contract with the underwriters, not a law. 180 days is the usual length. Forms of early release seen since 2020:
- "The earlier of" day 180 and the second trading day after the first or second earnings release. This can end the lock-up near day 90–110.
- A price trigger: 10–35% of locked shares freed when the price holds 20–50% above the offer price for 10 of 15 trading days.
- Tranches on set days (one large deal freed 25% at day 91).
- A pull-forward ahead of a trading blackout, with a minimum of 120–150 days.
- Employees allowed to sell 15–20% of holdings from the first day.

Waivers: the lead underwriters can release shares at any time. For officers and directors the release must be announced through a major news service two business days before it takes effect. A waiver often comes with a follow-on offering, which shows up as a new S-1 or F-1.
After expiry, affiliates are still limited each three months to the greater of 1% of the class or the average weekly volume of the prior four weeks, and file Form 144 for sales above 5,000 shares or $50,000. `edgar.py insiders` counts those forms.
A direct listing has no underwriters and no lock-up of this kind.
What the record shows about expiry: `evidence.md` E13.

## Other dates
| Event | When | What to know |
|---|---|---|
| Quiet period end | Rule minimum: 10 days after the IPO. Custom: research appears around day 25. Emerging growth companies are exempt from the rule | The deal's own banks publish first and are mostly favourable (E15). `lockup.py` prints both dates |
| Over-allotment option | Up to 15% more shares; usually exercisable for about 30 days, stated under "Underwriting" | Exercise is announced in an 8-K, 6-K or press release and raises the deal size and the share count |
| First earnings report | Not fixed. The first 10-Q is due within 45 days of effectiveness or on its normal due date, whichever is later | It can trigger lock-up tranches. Write "TBD" until the company announces the date |
The full calendar of events around an IPO, with their measured price effects (price support, index entry, options, first 13F, insider trading plans), is in `manipulation-watch`, its file timing.md.

## Watchlist rows
Write one row per date in the report's "Watchlist of key dates" table and in the watchlist file:

| Date | Company | Event | Basis |
|---|---|---|---|
| 2027-05-12 (est.) | Example Corp | Lock-up expiry, 82% of shares [S4] | 180 days from the prospectus date of 2026-11-12 [S4]; no early-release term found |
| TBD | Example Corp | Next earnings | Not announced |

## Sources
Cite the one you used as `[S#]`.
- SEC, "Initial Public Offerings: Lockup Agreements", https://www.sec.gov/answers/lockup.htm
- Cooley, "Early lock-up releases: overview and trends", 2025-01-20, https://capx.cooley.com/2025/01/20/early-lock-up-releases-overview-and-trends/
- FINRA Rule 5131 (waiver announcements), https://www.finra.org/rules-guidance/rulebooks/finra-rules/5131
- FINRA Rule 2241 (research quiet period), https://www.finra.org/rules-guidance/rulebooks/finra-rules/2241
- FINRA Rule 5110 (over-allotment cap), https://www.finra.org/rules-guidance/rulebooks/finra-rules/5110
- SEC, Rule 144, https://www.sec.gov/reports/rule-144-selling-restricted-control-securities
