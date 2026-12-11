---
name: portfolio-risk
description: Turns research into a portfolio plan - splits money between established holdings and an IPO sleeve, sets position sizes and caps with an exact-arithmetic script, stress-tests the plan, and keeps the watchlist, the journal and the sell rules. Use when the user asks how to split or allocate money, how much to put in one stock or in IPOs, about position size, diversification, risk limits, rebalancing or when to sell, or wants a watchlist updated or holdings reviewed.
---

# portfolio-risk

Mode: strict for the arithmetic and the limits; guided for the pros and cons.

If the request also asks which stocks or IPOs to buy, start with `invest-desk`: it runs the research and its gates before any allocation.

## Pick one
| Task | Open |
|---|---|
| Two or three ways to split the money, with caps and stress tests | `allocation.md` |
| Rules for entering, adding to, holding and selling a position | `position-rules.md` |
| Watchlist, journal, periodic review | `watchlist.md` |

## Rules
1. Read the profile file first (profile.md in the working folder): amount, horizon, risk tolerance, country and broker, markets, IPO access, currency. If a field is blank or still a placeholder, ask for it. Never assume an amount or a risk level.
2. Every percentage and money figure in a plan comes from the script. Paste its tables; do not do the arithmetic yourself:
   `python -I "$HOME/.claude/skills/portfolio-risk/scripts/sizing.py" --capital <amount> --risk <low|medium|high> --horizon <years> --ipo-picks <n>`
3. The option grid, the caps and the stress scenarios are desk heuristics. Say so wherever they appear. The plan is research for the investor's own decision, not personal financial advice. Lay out the options; do not pick one for the investor.
4. Money needed within 12 months and borrowed money do not go into stocks. Say this once if the profile suggests either.
5. No leverage, options or short selling in any plan from this skill.
6. Never place, prepare or simulate an order, and never ask for broker credentials. This skill plans; the investor acts.
7. The investor's amount, country, broker and holdings stay on this computer: never put them into a web search, a fetch or an agent's brief. When a fact depends on the broker or the country, ask the investor to confirm it with the broker.

## Before you answer
- [ ] The profile was read and no field was assumed
- [ ] Every figure is pasted from the sizing script, not computed by hand
- [ ] The grid, caps and scenarios are labelled as heuristics
- [ ] Nothing in the answer places or prepares an order, or picks an option for the investor
