---
name: invest-desk
description: Routes any stock or IPO investing task to the right specialist skill or research agent and enforces the desk's gates - sourced numbers, red-flag and manipulation checks, a bear case, an independent skeptic and a report lint. Use when the user wants to invest in or research IPOs or stocks, asks for a shortlist, a research report, a split between established stocks and IPOs, or a review of holdings, pastes an investment-analyst brief, or when it is unclear which investing skill fits.
---

# invest-desk

Mode: strict for the ledger, the gates and the report; guided inside each stage.

## Map
| Need | Go to |
|---|---|
| Route a request | Steps 1–3 below, every time |
| The exact report layout | `report-template.md` |
| Briefs for the three research agents | `agent-briefs.md` |
| Profile, folder layout | `workspace.md` |

## Never
- Never place, prepare or simulate an order, and never ask for or handle broker credentials. The desk researches; the investor acts.
- Never state or imply a guarantee, a certain gain, or a price target as a fact.
- Never put a number in an answer without its mark, and never fill a gap from memory (`market-data`, rules 1 and 7).
- Never pad a shortlist, and never soften a kill-level flag or an "avoid" verdict because the story is attractive.
- Never send the investor's amount, country, broker or holdings into a web search, a fetch or an agent brief.
- Never skip the SOURCES gate.

## Step 1: name the task
| The request | Stages, in order |
|---|---|
| A full brief: find IPOs, shortlist, red flags, allocation, report | PROFILE, BACKDROP, SCAN, DILIGENCE, SCREEN, ALLOCATE, REPORT, SOURCES, SKEPTIC, WATCH |
| "Which IPOs are coming or recently listed" | SCAN, REPORT, SOURCES |
| One company: "look at X", "red flags in X", "is X worth researching" | DILIGENCE, REPORT, SOURCES, SKEPTIC |
| "Is X a pump, a scam; I got this tip" | MANIPULATION, SOURCES |
| "Is X expensive; compare X with peers" | VALUE, SOURCES |
| "Analyse X's numbers; update my thesis after earnings" | ANALYSE, SOURCES |
| "How do I split my money; how much in X" | PROFILE, ALLOCATE, SOURCES |
| "When to buy or sell X; rules for a position" | RULES, SOURCES |
| "How are markets; is this a good time" | BACKDROP, SOURCES |
| "When does the lock-up end; key dates for X" | DATES, SOURCES |
| "What is coming up; review my watchlist or holdings" | WATCH, SOURCES |
| "What is new in stock manipulation" | MANIPULATION (its file latest.md), SOURCES |
| A single fact: a price, an underwriter, a filing date | DATA, SOURCES |
If two rows fit, run the longer one. If none fits and the request is about investing, ask one question to place it.

PROFILE runs only when the row lists it. Read the profile file, profile.md in the working folder (`workspace.md` has the format). A field that is blank or still reads like `[e.g. $10,000]` is not an answer: ask for every missing field in one question. A pasted brief with unfilled brackets counts as missing.

## Step 2: write the desk ledger
Show it before working and update it after every stage. Status: `✅` done, `⏳` pending, `⏭` skipped with the reason.
```
DESK LEDGER · as of 2026-11-29 · task: full IPO research
  PROFILE    ✅ medium risk, 3-5 years, US, aftermarket only
  BACKDROP   ⏳ macro-economics
  SCAN       ⏳ ipo-research: scan, agent invest-scout
  DILIGENCE  ⏳ agent invest-analyst, one per candidate, at most 8
  SCREEN     ⏳ ipo-research: screen, from the cards
  ALLOCATE   ⏳ portfolio-risk: allocation
  REPORT     ⏳ draft saved from the report template
  SOURCES    ⏳ report lint on the saved draft
  SKEPTIC    ⏳ agent invest-skeptic on the saved draft
  WATCH      ⏳ portfolio-risk: watchlist
```
For a single fact, one line is enough: `LEDGER: DATA ✅ edgar.py filings · SOURCES ✅ [S1]`.

## Step 3: run the stages
Before each stage, load its skill with the Skill tool and open the file the table names inside that skill. Work from that file, not from this summary.

| Stage | Skill, and the file to open in it | Who runs it |
|---|---|---|
| PROFILE | this skill: `workspace.md` | you |
| BACKDROP | `macro-economics` | you |
| SCAN | `ipo-research`: scan.md | agent `invest-scout` (keeps a hundred rows out of your context) |
| DILIGENCE | `ipo-research`: diligence.md; `stock-analysis`: valuation.md; `manipulation-watch` | agent `invest-analyst`, one per company |
| SCREEN | `ipo-research`: screen.md | you, from the analysts' cards |
| MANIPULATION | `manipulation-watch` | you |
| VALUE | `stock-analysis`: valuation.md | you |
| ANALYSE | `stock-analysis`: fundamentals.md, thesis.md | you |
| DATES | `ipo-research`: key-dates.md | you |
| ALLOCATE | `portfolio-risk`: allocation.md | you, always: it needs the profile |
| RULES | `portfolio-risk`: position-rules.md | you |
| DATA | `market-data` | you |
| REPORT | this skill: `report-template.md` | you |
| SOURCES | gate, below | you |
| SKEPTIC | gate, below | agent `invest-skeptic` |
| WATCH | `portfolio-risk`: watchlist.md | you |

A full run: the scout returns at most 8 candidates and names any it cut. Each candidate gets an analyst. You apply the screen to the returned cards and shortlist at most 5; the rest go to Rejected with the reason. Then allocate, save the draft report, lint it, send it to the skeptic, and only then present it.
Delegating: use the Agent tool with the named agent type and the brief from `agent-briefs.md`. Start analysts at most 4 at a time, in one message so they run together. If an agent type is not available, start a general-purpose agent and tell it to read that agent's file in `~/.claude/agents/` and follow it; say so in the ledger. Do not replace the skeptic with your own review: its value is that it has not seen your reasoning.

## Gates
| Gate | Applies when | Passes when |
|---|---|---|
| SOURCES | every answer | A saved report passes `python -I "$HOME/.claude/skills/invest-desk/scripts/report_lint.py" <file> --kind full` (`card` for one company, `scan` for a list). A short answer with no file: every number carries a mark and a source line |
| RED FLAGS | a company is shortlisted or carded | Its card has every row of the red-flag table read, and no kill-level flag |
| MANIPULATION | a company is shortlisted or carded | It has a verdict, and the verdict is not "avoid" |
| BEAR CASE | a company is shortlisted or carded | Its note has a bear case with a mechanism and a number, as specific as the bull case |
| SKEPTIC | the saved report contains a shortlist or a company card | `invest-skeptic` has read the saved report cold; each finding is fixed or listed under "Skeptic findings not resolved" |
Loop: run the lint, fix, run again. It lists every finding in one pass, and any exit code but 0 means not passed. After 3 rounds stop and list the remaining FAIL lines in the answer. One skeptic round is enough; run the lint again after acting on it.

## Finishing
Save the report as `research/<YYYY-MM-DD>-<slug>.md`. In the chat give: the shortlist comparison table, one paragraph per company, the allocation table, the watchlist of dates, what was not checked, and the path of the full file. Then update the watchlist file. Add a journal entry only for a decision the investor made.
State once, plainly: the base rate (`ipo-research` rule 1), that any pick can lose most of its value, and that this is research, not advice.
