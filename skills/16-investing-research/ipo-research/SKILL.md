---
name: ipo-research
description: Researches IPOs and recently listed companies - builds the list of upcoming and recent listings, screens it on evidence-based criteria, reads the S-1, F-1 or 424B4 for red flags, and works out lock-up and quiet-period dates. Use when the user asks about IPOs, new listings, a prospectus or S-1, lock-up expiry, IPO red flags, or whether a new listing deserves a closer look. A full research run or a request to invest goes through invest-desk first.
---

# ipo-research

Mode: strict. Open one file from the table and follow its steps in order.

If the request is to find what to invest in, to say which listings are worth attention, to produce a shortlist or a report, or to decide how much to buy, start with `invest-desk`: it adds the investor's profile, the gates and the independent review. Use this skill directly for one of the tasks below.

## Pick one
| Task | Open |
|---|---|
| Build the list: IPOs expected in the next 60 days and listed in the last 12 months | `scan.md` |
| Cut researched candidates to a shortlist of at most 5 | `screen.md` |
| One company: read the prospectus, check the red flags, write its card | `diligence.md` |
| Lock-up expiry, quiet-period end, other key dates | `key-dates.md` |
| A base rate, or any number about how IPOs perform | `evidence.md` |
| A Hong Kong listing, a foreign issuer listing in the US, or how to get shares at the offer price | `markets.md` |

Data commands and citation rules come from `market-data`. Load it first if it is not loaded.

## Rules for every IPO task
1. The default answer is no. Bought at the first close, the average US IPO lagged the market by about 20 points over three years and 60% returned zero or less (`evidence.md` E1, E2). Say this once in any answer that puts an IPO forward.
2. Ask which game the investor is in (profile line "IPO access"). Buyers at the offer price earned the first-day pop; buyers in the aftermarket did not, and that is where the underperformance sits (E5). Most individuals are aftermarket buyers. If the profile is silent, assume aftermarket and say so.
3. Never predict a first-day pop. Never rank on oversubscription, grey-market premium or social-media interest: none of them measures value.
4. Never pad. If fewer than 5 companies pass the screen, list fewer.
5. Apply the hard exclusions and never bring an excluded company back: SPACs and unit offerings; offer price under $5; deal under $25 million; best-efforts or no-minimum offerings; going-concern doubt; a regulatory trading halt. Reasons are in `evidence.md` (E11, E12, E14).
6. A lock-up date is `(est.)` unless a filing or a company announcement states the date itself.
7. If the company is Anthropic, or its main business depends on Anthropic, write at the top of its note: "Conflict: this analysis is written by a model made by Anthropic." Then analyse it by the same rules.

## Before you answer
- [ ] The checklist of the file you opened is fully ticked
- [ ] The base rate is stated once
- [ ] Every excluded or rejected company is listed with the reason
- [ ] Every lock-up date follows rule 6

## Scripts in this skill
`python -I "$HOME/.claude/skills/ipo-research/scripts/lockup.py" --anchor <prospectus date>` gives lock-up and quiet-period dates. Details in `key-dates.md`.
