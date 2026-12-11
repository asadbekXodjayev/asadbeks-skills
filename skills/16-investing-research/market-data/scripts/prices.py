"""Daily price and volume history for one ticker, with the statistics IPO research needs.

Usage:
  python -I prices.py EXMP [--ipo-price 17.00] [--range 2y] [--json]
  python -I prices.py 0700.HK        (Yahoo suffixes: .HK Hong Kong, .L London, .T Tokyo)
  python -I prices.py --batch "WWB:17,ANT:83,XYZ"     one table line per ticker (ticker:offer price)

Source: Yahoo Finance chart endpoint. UNOFFICIAL: no service guarantee, Yahoo's terms
restrict automated collection, and figures can differ from the exchange's own. Use it for a
personal, low-volume read (responses are cached 30 minutes) and confirm any price you act
on with your broker.

Closes come from the source already adjusted for share splits (not for dividends). The
offer price you pass is the original one, so it is rescaled by every split since listing
before any comparison, and the output says so. If the history in the chosen range starts
after the first trading day, the comparison with the offer price is not made at all.

What it reports: return against the offer price and the first close, drawdown, the biggest
one-day moves, liquidity, the best run-up within 30 sessions, a collapse (a fall of 50% or
more within 3 sessions) and volume spikes (volume at least 5x the prior 20-session median
together with a move of 20% or more; a stock's first five sessions cannot be tested).
The thresholds are screening conventions, not a legal test: they point at days to
investigate. Standard library only.
"""
import argparse
import json
import re
import statistics
import sys
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _http  # noqa: E402
from _http import FetchError  # noqa: E402

URL = "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range={span}&interval=1d&events=split"
RANGES = ("1mo", "3mo", "6mo", "1y", "2y", "5y", "max")
TICKER = re.compile(r"^[A-Z0-9][A-Z0-9.\-]{0,11}$")
COLLAPSE_PCT = -50.0
COLLAPSE_SESSIONS = 3
RUN_UP_SESSIONS = 30
MAX_BATCH = 80
BATCH_HEADER = ("| Ticker | Last close | Date | First day vs offer | vs offer | vs first close | Max drawdown "
                "| Avg daily value (20 sessions) | Collapse | Volume spikes |\n|---|---|---|---|---|---|---|---|---|---|")


def _clean(text, limit=80):
    return _http.clean_text(text, limit)


def norm_ticker(text):
    ticker = str(text).strip().upper()
    if not TICKER.match(ticker):
        raise ValueError("ticker: letters, digits, dot and hyphen only (max 12), for example EXMP or 0700.HK")
    return ticker


def _at(values, index):
    return values[index] if values and index < len(values) else None


def _day(stamp, offset):
    return datetime.fromtimestamp(stamp + offset, tz=timezone.utc).date()


def parse_chart(payload):
    """(meta, bars) from a Yahoo chart response. Bars without a positive close are dropped."""
    try:
        chart = payload.get("chart") or {}
        result = chart.get("result") or []
        if not result:
            error = chart.get("error") or {}
            raise FetchError(f"no price data ({_clean(error.get('description') or error.get('code') or 'empty result')})")
        raw = result[0]
        info = raw.get("meta") or {}
        offset = int(info.get("gmtoffset") or 0)
        quote = ((raw.get("indicators") or {}).get("quote") or [{}])[0] or {}
        bars = []
        for index, stamp in enumerate(raw.get("timestamp") or []):
            close = _at(quote.get("close"), index)
            if close is None or float(close) <= 0:
                continue
            bars.append({
                "date": _day(stamp, offset),
                "open": _at(quote.get("open"), index), "high": _at(quote.get("high"), index),
                "low": _at(quote.get("low"), index), "close": float(close),
                "volume": _at(quote.get("volume"), index) or 0,
            })
        if not bars:
            raise FetchError("no usable price rows in the response")
        splits = []
        for item in ((raw.get("events") or {}).get("splits") or {}).values():
            numerator, denominator = float(item["numerator"]), float(item["denominator"])
            if numerator > 0 and denominator > 0:
                splits.append({"date": _day(item["date"], offset), "numerator": numerator, "denominator": denominator})
        first_trade = info.get("firstTradeDate")
        meta = {"symbol": _clean(info.get("symbol"), 12), "name": _clean(info.get("longName") or info.get("shortName")),
                "exchange": _clean(info.get("fullExchangeName") or info.get("exchangeName"), 30),
                "currency": _clean(info.get("currency"), 5), "type": _clean(info.get("instrumentType"), 20),
                "first_trade_date": _day(first_trade, offset) if first_trade is not None else None,
                "splits": sorted(splits, key=lambda s: s["date"])}
        return meta, bars
    except FetchError:
        raise
    except (AttributeError, KeyError, IndexError, TypeError, ValueError, OverflowError, OSError):
        raise FetchError("price data came back in an unexpected shape") from None


def _pct(new, old):
    return (new / old - 1) * 100


def _point(bar):
    return {"date": bar["date"], "close": bar["close"]}


def stats(bars, ipo_price=None, window=20, spike_volume=5.0, spike_move=20.0, splits=(), first_trade_date=None):
    """Statistics over daily bars (oldest first). Percentages are in percent, not fractions.

    splits: split events from parse_chart; first_trade_date: the listing's first trading day.
    """
    if not bars:
        raise ValueError("no price bars")
    if ipo_price is not None and ipo_price <= 0:
        raise ValueError("offer price must be greater than zero")
    closes = [bar["close"] for bar in bars]
    count = len(bars)
    out = {"sessions": count, "first": _point(bars[0]), "last": _point(bars[-1]),
           "since_first_close_pct": _pct(closes[-1], closes[0]),
           "high": _point(max(bars, key=lambda b: b["close"])), "low": _point(min(bars, key=lambda b: b["close"]))}
    starts_late = first_trade_date is not None and bars[0]["date"] > first_trade_date
    if ipo_price is not None and starts_late:
        out["offer_comparison_skipped"] = True
    elif ipo_price is not None:
        applied = [s for s in splits if s["date"] > bars[0]["date"]]
        adjusted = ipo_price
        for split in applied:   # a 10:1 split divides every earlier price by 10
            adjusted = adjusted * split["denominator"] / split["numerator"]
        out["ipo_price"], out["ipo_price_adjusted"], out["splits_applied"] = ipo_price, adjusted, applied
        out["first_day_pop_pct"] = _pct(closes[0], adjusted)
        out["since_offer_pct"] = _pct(closes[-1], adjusted)

    peak, worst, dd_peak, dd_trough = bars[0], 0.0, bars[0], bars[0]
    for bar in bars:
        if bar["close"] > peak["close"]:
            peak = bar
        fall = _pct(bar["close"], peak["close"])
        if fall < worst:
            worst, dd_peak, dd_trough = fall, peak, bar
    out["max_drawdown_pct"], out["drawdown_peak"], out["drawdown_trough"] = worst, _point(dd_peak), _point(dd_trough)

    moves = [{"date": bars[i]["date"], "pct": _pct(closes[i], closes[i - 1])} for i in range(1, count)]
    out["biggest_drop"] = min(moves, key=lambda m: m["pct"]) if moves else None
    out["biggest_gain"] = max(moves, key=lambda m: m["pct"]) if moves else None

    spikes = []
    for i in range(1, count):
        prior = [bar["volume"] for bar in bars[max(0, i - window):i] if bar["volume"]]
        if len(prior) < 5:
            continue
        typical = statistics.median(prior)
        move = moves[i - 1]["pct"]
        if typical > 0 and bars[i]["volume"] >= spike_volume * typical and abs(move) >= spike_move:
            spikes.append({"date": bars[i]["date"], "pct": move, "volume_multiple": bars[i]["volume"] / typical})
    out["spikes"] = spikes

    worst_fall = None
    for i in range(count):
        for span in range(1, COLLAPSE_SESSIONS + 1):
            if i - span >= 0:
                fall = _pct(closes[i], closes[i - span])
                if worst_fall is None or fall < worst_fall["pct"]:
                    worst_fall = {"pct": fall, "start": bars[i - span]["date"], "end": bars[i]["date"], "sessions": span}
    out["collapse"] = worst_fall if worst_fall and worst_fall["pct"] <= COLLAPSE_PCT else None

    best = None
    for i in range(count):
        for j in range(i + 1, min(count, i + RUN_UP_SESSIONS + 1)):
            gain = _pct(closes[j], closes[i])
            if best is None or gain > best["pct"]:
                best = {"pct": gain, "start": bars[i]["date"], "end": bars[j]["date"], "sessions": j - i}
    out["run_up"] = best

    volumes = [bar["volume"] for bar in bars if bar["volume"]]
    out["median_volume"] = statistics.median(volumes) if volumes else 0
    recent = bars[-20:]
    out["avg_dollar_volume_20"] = sum(bar["close"] * bar["volume"] for bar in recent) / len(recent)
    return out


def _ratio(split):
    return f"{split['numerator']:g}:{split['denominator']:g} on {split['date']}"


def render(meta, s, retrieved, url):
    cur = meta.get("currency") or ""
    first, last = s["first"], s["last"]
    lines = [f"{meta.get('symbol')} · {meta.get('name') or 'n/a'} · {meta.get('exchange') or 'n/a'} · {cur} · "
             f"{s['sessions']} sessions from {first['date']} to {last['date']}"]
    versus = f"vs first close in this range {first['close']:.2f}: {s['since_first_close_pct']:+.1f}%"
    if "ipo_price" in s:
        offer = s["ipo_price_adjusted"]
        if s["splits_applied"]:
            lines.append(f"Share split since listing: {'; '.join(_ratio(x) for x in s['splits_applied'])}. "
                         f"The offer price of {s['ipo_price']:.2f} is compared as {offer:.2f}, on the same basis as the closes.")
        versus = f"vs offer {offer:.2f}: {s['since_offer_pct']:+.1f}%; " + versus
        lines.append(f"First session: close {first['close']:.2f} on {first['date']}, {s['first_day_pop_pct']:+.1f}% vs offer")
    elif s.get("offer_comparison_skipped"):
        lines.append(f"The history in this range starts on {first['date']}, after the first trading day: the comparison "
                     "with the offer price is not made. Use --range 5y or --range max to include the listing.")
    lines.append(f"Last close: {last['close']:.2f} on {last['date']} ({versus})")
    lines.append(f"Closing range: high {s['high']['close']:.2f} ({s['high']['date']}), low {s['low']['close']:.2f} ({s['low']['date']})")
    lines.append(f"Max drawdown: {s['max_drawdown_pct']:.1f}% from {s['drawdown_peak']['close']:.2f} ({s['drawdown_peak']['date']}) "
                 f"to {s['drawdown_trough']['close']:.2f} ({s['drawdown_trough']['date']})")
    if s["biggest_drop"]:
        lines.append(f"Biggest one-day moves: {s['biggest_drop']['pct']:+.1f}% on {s['biggest_drop']['date']}; "
                     f"{s['biggest_gain']['pct']:+.1f}% on {s['biggest_gain']['date']}")
    lines.append(f"Liquidity: median volume {s['median_volume']:,.0f} shares; average daily value over the last "
                 f"20 sessions {s['avg_dollar_volume_20']:,.0f} {cur}")
    if s["run_up"]:
        lines.append(f"Best run-up within {RUN_UP_SESSIONS} sessions: {s['run_up']['pct']:+.1f}% "
                     f"({s['run_up']['start']} to {s['run_up']['end']})")
    if s["collapse"]:
        lines.append(f"COLLAPSE: {s['collapse']['pct']:.1f}% in {s['collapse']['sessions']} session(s), "
                     f"{s['collapse']['start']} to {s['collapse']['end']}. Read the filings of those days before judging it.")
    else:
        lines.append(f"Collapse (fall of {abs(COLLAPSE_PCT):.0f}% or more within {COLLAPSE_SESSIONS} sessions): none")
    if s["spikes"]:
        lines.append("Volume spikes (5x usual volume with a 20%+ move): " + "; ".join(
            f"{k['date']} {k['pct']:+.1f}% on {k['volume_multiple']:.0f}x volume" for k in s["spikes"][-8:]))
    else:
        lines.append("Volume spikes (5x usual volume with a 20%+ move): none")
    if s["sessions"] <= 5:
        lines.append("Volume-spike test: not tested, it needs 5 earlier sessions.")
    elif s["sessions"] < 26:
        lines.append(f"Volume-spike test covered sessions 6 to {s['sessions']} only; the first five cannot be tested.")
    lines.append("Unofficial source; closes are adjusted for share splits by the source, not for dividends. Confirm any "
                 "price you act on with your broker. Thresholds are screening conventions that point at days to investigate.")
    lines.append(f"source: Yahoo Finance chart (unofficial), {meta.get('symbol')} · published n/a · retrieved {retrieved} · {url}")
    return "\n".join(lines)


def parse_batch(text):
    """'WWB:17,ANT:83,XYZ' -> [(ticker, offer price or None)]."""
    items = [part.strip() for part in str(text).split(",") if part.strip()]
    if not items:
        raise ValueError("give at least one ticker")
    if len(items) > MAX_BATCH:
        raise ValueError(f"at most {MAX_BATCH} tickers per run")
    pairs = []
    for item in items:
        ticker, _, price = item.partition(":")
        offer = None
        if price.strip():
            try:
                offer = float(price)
            except ValueError:
                raise ValueError(f"offer price for {ticker.strip()} must be a number") from None
            if not 0 < offer < 1e9:
                raise ValueError(f"offer price for {ticker.strip()} must be greater than zero")
        pairs.append((norm_ticker(ticker), offer))
    return pairs


def batch_row(ticker, s):
    first_day = f"{s['first_day_pop_pct']:+.1f}%" if "first_day_pop_pct" in s else "n/a"
    offer = f"{s['since_offer_pct']:+.1f}%" if "since_offer_pct" in s else "n/a"
    collapse = f"{s['collapse']['pct']:.0f}% by {s['collapse']['end']}" if s["collapse"] else "none"
    return (f"| {ticker} | {s['last']['close']:.2f} | {s['last']['date']} | {first_day} | {offer} "
            f"| {s['since_first_close_pct']:+.1f}% | {s['max_drawdown_pct']:.1f}% "
            f"| {s['avg_dollar_volume_20'] / 1e6:,.1f}m | {collapse} | {len(s['spikes'])} |")


def batch_error_row(ticker, message):
    return f"| {ticker} | no data ({_clean(message, 50)}) | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |"


def batch_source_line(first_ticker, span, retrieved):
    """One source line with a URL that opens; the other tickers follow the same pattern."""
    return (f"source: Yahoo Finance chart (unofficial), one page per ticker, shown for {first_ticker} "
            f"(put another ticker in its place) · published n/a · retrieved {retrieved} · "
            + URL.format(ticker=first_ticker, span=span))


def _load(ticker, span, offer):
    meta, bars = parse_chart(_http.fetch_json(URL.format(ticker=ticker, span=span), ttl=1800))
    return meta, stats(bars, ipo_price=offer, splits=meta["splits"], first_trade_date=meta["first_trade_date"])


def _run_batch(text, span):
    pairs = parse_batch(text)
    print(BATCH_HEADER)
    for ticker, offer in pairs:
        try:
            print(batch_row(ticker, _load(ticker, span, offer)[1]))
        except (ValueError, FetchError) as exc:
            print(batch_error_row(ticker, str(exc)))
        except Exception as exc:    # one odd response must not stop the other rows
            print(batch_error_row(ticker, f"unexpected data ({type(exc).__name__})"))
    print("Unofficial source; closes adjusted for share splits by the source, in each listing's own currency; the offer "
          "price is rescaled for splits. 'n/a' against the offer means the history starts after the listing. "
          "'Collapse' = a fall of 50% or more within 3 sessions; 'Volume spikes' = days with 5x usual volume and "
          "a 20%+ move, tested from the sixth session on.")
    print(batch_source_line(pairs[0][0], span, _http.today_utc()))


def _jsonable(value):
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, dict):
        return {key: _jsonable(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_jsonable(item) for item in value]
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description="Price history and IPO statistics (unofficial Yahoo endpoint).")
    parser.add_argument("ticker", nargs="?")
    parser.add_argument("--batch", help='many tickers, one line each: "WWB:17,ANT:83,XYZ" (ticker:offer price)')
    parser.add_argument("--ipo-price", type=float, help="original offer price, to measure returns against it")
    parser.add_argument("--range", dest="span", choices=RANGES, default="2y")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    _http.setup_stdout()
    if args.batch:
        try:
            _run_batch(args.batch, args.span)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        return 0
    if not args.ticker:
        parser.error("give a ticker, or --batch")
    try:
        ticker = norm_ticker(args.ticker)
        url = URL.format(ticker=ticker, span=args.span)
        meta, summary = _load(ticker, args.span, args.ipo_price)
    except (ValueError, FetchError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(_jsonable({"meta": meta, "stats": summary, "retrieved": _http.today_utc(), "url": url}), indent=1))
    else:
        print(render(meta, summary, retrieved=_http.today_utc(), url=url))
    return 0


if __name__ == "__main__":
    sys.exit(_http.guarded(main))
