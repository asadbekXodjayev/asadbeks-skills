# Agent briefs

Contents: Rules for every brief · invest-scout · invest-analyst · invest-skeptic · Reading what comes back

## Rules for every brief
- An agent knows only what the brief says. Give it the as-of date, the scope, and what you have already ruled out.
- Never include the investor's amount, country, broker, holdings or name. No agent needs them.
- Do not pass your own view of a company to the analyst or the skeptic: an agent handed a conclusion tends to return it confirmed.
- Agents return text. You write the files, except that the scout saves the universe table.
- If a brief below has a line you cannot fill, write "unknown" rather than guessing.

## invest-scout
Use for the SCAN stage. One scout per run.
```
Build the IPO universe as of <YYYY-MM-DD> by following ipo-research, file scan.md, steps 1 to 9.
Markets: <US only | US and Hong Kong>. For any market the scripts do not cover, follow ipo-research, file markets.md, and say what you could not cover.
Save the full table to <absolute path of the working folder>/research/<YYYY-MM-DD>-ipo-universe.md.
Return: the counts line; the candidate rows only (at most 8), each with its CIK; the candidates you cut and why; every row with a tape flag; the months, tickers or pages that failed to load; and the Sources lines.
```

## invest-analyst
Use for the DILIGENCE stage. One analyst per company, started at most 4 at a time, at most 8 in a run.
```
Research one company as of <YYYY-MM-DD> and return its card.
Company: <name> (<ticker or "not yet listed">, <exchange>). First traded <date or "not yet priced"> at an offer price of <price or "range ...">. CIK <number or "unknown">.
1. Follow ipo-research, file diligence.md, every step in order. Read every row of the red-flag table.
2. Lock-up and other dates: ipo-research, file key-dates.md.
3. Valuation against peers: stock-analysis, file valuation.md.
4. Every gate and all five criteria of ipo-research, file screen.md: PASS, FAIL or UNKNOWN, each with its number and source.
5. Run the manipulation-watch checklist and give its verdict.
Return, in this order: the card exactly in the diligence.md layout; the red-flag table with "clear", "flag", "not checked" or "not applicable" on every row; the screen results; the peer table with the excluded companies and reasons; the manipulation verdict block; the watchlist rows; Data gaps; Not checked; Sources.
Report what you find, including reasons not to invest. Do not recommend buying or selling.
```

## invest-skeptic
Use for the SKEPTIC gate, after the draft report is saved and has passed the lint.
```
Review the investment research report at <absolute path>, written as of <YYYY-MM-DD>. Lint kind: <full | card | scan>.
You have not seen how it was made; judge only what is on the page and what you can check.
Return findings ranked most serious first, each with the line or section, what is wrong, and what you checked.
Do not rewrite the report and do not add picks.
```
The agent's own instructions tell it what to test. Do not add your reasoning or the analysts' notes to the brief.

## Reading what comes back
- A card with "not checked" on a kill-level red-flag row has not passed the RED FLAGS gate. Read that row's source yourself, or keep the company out of the shortlist and list it under Rejected as "could not verify".
- If two analysts used different peers for similar companies, say so in the report.
- An agent's summary is evidence, not proof. Before a number from an agent goes into the comparison table, confirm it has a Sources line, and check one number per company against its source yourself.
- An agent that failed or ran out of turns: say so under "Not checked" and name the company. Do not fill its place from memory.
- An agent cannot ask the investor anything. Signal 1 of the manipulation check (where the idea came from) comes back "not checked": ask the investor yourself and complete the verdict before the company can be shortlisted.
- Run the lint on the assembled report, not on the agent's reply. A card usually needs a few marks moved: a mark must follow its number, and each clause after a semicolon needs its own. Move or add marks only from the agent's Sources lines; a number with no source there goes to Data gaps.
- A number an agent took through a fetch tool is a summary of a page. Before it enters the comparison table, read it in the filing with `edgar.py text` (earnings releases are exhibit 99.1 of an 8-K).
