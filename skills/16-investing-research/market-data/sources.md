# Sources beyond the scripts

Contents: What each source is good for · Blocked or paid · Optional keyed feeds and MCP servers

Checked 2026-11-29. Re-check a row before relying on it if that date is more than six months old.

## What each source is good for
| Source | Authoritative for | How to reach it | Limits |
|---|---|---|---|
| SEC EDGAR filings | Deal terms, financials, holders, lock-up wording, auditor, risk factors | `edgar.py` | 10 requests a second; declared contact asked for |
| SEC daily form index | Who filed S-1, F-1, 424B4, RW on a given day | `edgar.py new` | Form type only: resale S-1s look like IPOs |
| SEC company facts (XBRL) | Reported figures by period with the filing they came from | `edgar.py facts`, `screen` | Empty until the first periodic report; custom and segment tags left out |
| SEC full-text search | Which filings since 2001 contain an exact phrase | `edgar.py search` | First page of hits only; a phrase match is not a finding |
| Nasdaq IPO calendar | List of priced, upcoming, filed, withdrawn deals on NYSE and Nasdaq | `ipo_calendar.py` | Unofficial; first trading day, not pricing day; SPACs mixed in |
| Nasdaq Trader halt feed | Halts and reason codes for US-listed securities | `halts.py` | Recent days only per request; one request per day scanned |
| Yahoo chart | Daily price and volume, any exchange Yahoo covers | `prices.py` | Unofficial; terms restrict automated collection; unadjusted here |
| FRED | Rates, spreads, VIX, index levels | `fred.py` | Daily series lag a day or two |
| Ritter IPO data | Base rates, underwriter ranks | `ipo-research`, file `evidence.md` | PDFs and one .xls; updated a few times a year |
| HKEX news | Hong Kong prospectuses, allotment results | `ipo-research`, file `markets.md` | No script; fetch pages |
| FINRA BrokerCheck | An underwriter's or broker's disciplinary record | brokercheck.finra.org, search the firm | Manual |
| PCAOB | An auditor's inspection reports and sanctions | pcaobus.org | Site refused automated requests when checked |

## Blocked or paid when checked
Do not spend calls on these: NYSE IPO-centre feed (403), MarketBeat lock-up page (browser check), Stooq price CSV (browser check, key since 2026), the old EDGAR search path `efts.sec.gov/LatestSearch/` (403; the script uses the current one), Renaissance Capital calendar API (paid; its web calendar page is readable), IPOScoop lock-up and quiet-period pages (subscribers only). StockAnalysis.com IPO pages load, but its terms bar scripts and scrapers.

## Optional keyed feeds and MCP servers
None is installed or needed. If the investor has a key or wants one, these are the candidates; each needs its own reading before use.
| Feed | Gives | Key and free tier | Licence of the MCP server |
|---|---|---|---|
| Finnhub `/calendar/ipo` | IPO calendar | free key, 60 calls a minute | n/a (API only) |
| Alpha Vantage `IPO_CALENDAR` | upcoming IPOs, CSV | free key, 25 calls a day | official MCP, MIT |
| Massive (was Polygon) `/vX/reference/ipos` | IPO list, prices | free key, 5 calls a minute | official MCP, MIT |
| Financial Modeling Prep IPO calendar | IPO calendar | not in the free plan | n/a |
| SEC EDGAR MCP (stefanoamorelli) | filings as tools | no key; contact string | AGPL-3.0 |
| FRED MCP (stefanoamorelli) | FRED series as tools | free FRED key | AGPL-3.0 |
| EdgarTools (Python package) | structured S-1 and 424B4 objects | no key; contact string; `pip install` | MIT |
