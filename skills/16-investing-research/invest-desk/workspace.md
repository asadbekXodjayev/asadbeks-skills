# Workspace: profile and folder layout

Contents: Folder layout · Profile format · Asking for the profile · Privacy

## Folder layout
The working folder is the folder Claude was started in. All investing files live there:
```
profile.md          the investor's own answers; read at step 0
watchlist.md        companies followed and their dated events   (format: portfolio-risk, file watchlist.md)
journal.md          thesis records and decisions                (format: portfolio-risk, file watchlist.md)
research/           dated reports, company cards, universe tables
```
Create a missing file or folder when a stage first needs it. Downloaded filings and the request cache are kept outside the working folder, in `~/.invest-desk/cache/`.

## Profile format
```
# Investor profile
Updated: <YYYY-MM-DD>

- Amount to invest: <number and currency>
- Time horizon: <years>
- Risk tolerance: <low | medium | high>
- Country and broker: <country>, <broker>
- Markets I can access: <for example US, Hong Kong>
- IPO access: <offer price via <broker>, with <conditions> | aftermarket only | not sure>
- Home currency: <code>
- Broker costs: <fixed fee per trade>, <percent per trade>, <smallest sensible trade>
- Money needed within 12 months: <yes | no>
- Notes: <anything the investor wants the desk to respect, for example sectors to avoid>
```

## Asking for the profile
- Ask once, for every missing field together. Offer the choices where the format lists them.
- "Not sure" is an allowed answer for IPO access and broker costs. Then assume aftermarket only, and zero costs with a warning that fees were not counted. Say which assumptions you made.
- Never guess the amount, the horizon or the risk tolerance, and never take them from an example in a pasted prompt.
- If the horizon is under 3 years or the money is needed within 12 months, say what that does to the plan before running it (`portfolio-risk`, file `allocation.md`).
- Write the answers to `profile.md` and show the investor the file path.

## Privacy
The profile, the watchlist and the journal stay on this computer. Do not put their contents into a web search, a fetch, or an agent brief. Company names and tickers are public and may be searched; the fact that this investor holds or watches them is not.
