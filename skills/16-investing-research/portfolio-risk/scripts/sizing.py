"""Allocation options and position sizes for a core + IPO-sleeve portfolio.

Usage:
  python -I sizing.py --capital 10000 --risk medium --horizon 4 --ipo-picks 5
                      [--fee-fixed 1] [--fee-pct 0.05] [--min-position 50] [--currency USD]
  python -I sizing.py --capital 10000 --ipo-pct 12 --max-ipo-position 3 --ipo-picks 4
                      (one custom option instead of the grid)

The option grid and the stress scenarios are desk HEURISTICS: not facts, not
forecasts, not personal advice. Arithmetic is exact (Decimal); figures are marked (calc).
No network access. Standard library only.
"""
import argparse
import re
import sys
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal, InvalidOperation

CENT = Decimal("0.01")
TENTH = Decimal("0.1")
HUNDRED = Decimal(100)
FEE_WARN_PCT = Decimal(1)
MAX_CAPITAL = Decimal("1e12")      # beyond any private portfolio; a larger figure is a typing slip
CURRENCY = re.compile(r"^[A-Z]{3}$")

# label, IPO sleeve % of capital, max % of capital per IPO position, max % per single established stock
GRID = {
    "low": (("A cautious", 0, 0, 5), ("B base", 3, 1, 5), ("C stretch", 5, 1, 5)),
    "medium": (("A cautious", 5, 2, 8), ("B base", 10, 2.5, 8), ("C stretch", 15, 3, 8)),
    "high": (("A cautious", 10, 3, 10), ("B base", 20, 4, 10), ("C stretch", 30, 5, 10)),
}
ORDER = ("low", "medium", "high")
NO_IPO = (("A only option", 0, 0, 5),)
NO_IPO_LABEL = "no IPO sleeve (horizon under 1 year)"
# name, shock to established holdings %, shock to the IPO sleeve %
DEFAULT_SCENARIOS = (("Bad year", -20, -55), ("Crash", -50, -75))


def _dec(value, name):
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{name} must be a number, got {value!r}") from None
    if not number.is_finite():
        raise ValueError(f"{name} must be a finite number")
    return number


def _pct(value, name):
    number = _dec(value, name)
    if not 0 <= number <= 100:
        raise ValueError(f"{name} must be between 0 and 100")
    return number


def effective_risk(risk, horizon_years=None):
    """Risk level actually used: one step lower under 3 years, no IPO sleeve under 1 year."""
    if risk not in GRID:
        raise ValueError(f"risk must be one of {', '.join(ORDER)}")
    if horizon_years is None:
        return risk
    horizon = _dec(horizon_years, "horizon")
    if horizon < 0:
        raise ValueError("horizon must not be negative")
    if horizon < 1:
        return NO_IPO_LABEL
    if horizon < 3:
        return ORDER[max(ORDER.index(risk) - 1, 0)]
    return risk


def options(risk, horizon_years=None):
    """The 2-3 default splits for a risk level and horizon."""
    used = effective_risk(risk, horizon_years)
    rows = NO_IPO if used == NO_IPO_LABEL else GRID[used]
    return [
        {
            "label": label,
            "ipo_pct": ipo,
            "max_ipo_position_pct": cap,
            "max_established_position_pct": established_cap,
            "risk_used": used,
        }
        for label, ipo, cap, established_cap in rows
    ]


def allocate(capital, ipo_pct, n_ipo, max_ipo_position_pct, fee_fixed=0, fee_pct=0, min_position=0):
    """Split capital into established holdings and n equal IPO positions under a per-position cap."""
    capital = _dec(capital, "capital")
    if capital > MAX_CAPITAL:
        raise ValueError(f"capital must be at most {MAX_CAPITAL:,.0f}")
    capital = capital.quantize(CENT, rounding=ROUND_DOWN)
    if capital <= 0:
        raise ValueError("capital must be greater than zero")
    ipo_pct = _pct(ipo_pct, "ipo_pct")
    cap_pct = _pct(max_ipo_position_pct, "max_ipo_position_pct")
    fee_pct = _pct(fee_pct, "fee_pct")
    fee_fixed = _dec(fee_fixed, "fee_fixed")
    min_position = _dec(min_position, "min_position")
    if fee_fixed < 0 or min_position < 0:
        raise ValueError("fees and minimum position must not be negative")
    if isinstance(n_ipo, bool) or not isinstance(n_ipo, int) or n_ipo < 0:
        raise ValueError("n_ipo must be a whole number, zero or more")

    warnings = []
    ipo_target = (capital * ipo_pct / HUNDRED).quantize(CENT, rounding=ROUND_DOWN)
    position = Decimal("0.00")
    cap_binds = False
    if n_ipo > 0 and ipo_target > 0:
        equal_share = (ipo_target / n_ipo).quantize(CENT, rounding=ROUND_DOWN)
        cap_amount = (capital * cap_pct / HUNDRED).quantize(CENT, rounding=ROUND_DOWN)
        position = min(equal_share, cap_amount)
        cap_binds = cap_amount < equal_share
        if equal_share == 0:
            warnings.append(
                f"The IPO sleeve is too small to split into {n_ipo} positions of a cent or more: "
                "nothing is allocated to IPOs (calc)."
            )
        elif cap_binds:
            warnings.append(
                f"Position cap binds: {n_ipo} picks at {cap_pct}% each cannot fill a {ipo_pct}% sleeve, "
                "so the rest stays in established holdings (calc)."
            )
    elif ipo_target > 0:
        warnings.append("No IPO picks: the whole IPO sleeve stays in established holdings.")
    allocated = (position * n_ipo).quantize(CENT)
    established = capital - allocated

    round_trip = Decimal("0.00")
    round_trip_pct = Decimal("0.00")
    if position > 0:
        round_trip = (2 * fee_fixed + 2 * position * fee_pct / HUNDRED).quantize(CENT, rounding=ROUND_HALF_UP)
        round_trip_pct = (round_trip / position * HUNDRED).quantize(CENT, rounding=ROUND_HALF_UP)
        if round_trip_pct > FEE_WARN_PCT:
            warnings.append(
                f"Round-trip fees are {round_trip_pct}% of each IPO position, over the {FEE_WARN_PCT}% line: "
                "use fewer, larger positions or a cheaper broker (calc)."
            )
        if position < min_position:
            warnings.append(
                f"Each IPO position ({position}) is below the stated minimum ({min_position}): "
                "use fewer picks, and if one pick is still too small the IPO sleeve is not practical "
                "at this amount (calc)."
            )
    # The two shares are shown to one decimal and must add up to 100.0: round one, derive the other.
    allocated_pct = (allocated / capital * HUNDRED).quantize(TENTH, rounding=ROUND_HALF_UP)
    return {
        "capital": capital,
        "ipo_target": ipo_target,
        "ipo_position": position,
        "ipo_positions": n_ipo if position > 0 else 0,
        "ipo_allocated": allocated,
        # Cent-level rounding dust is not reported as an unfilled sleeve.
        "ipo_unfilled": ipo_target - allocated if position == 0 or cap_binds else Decimal("0.00"),
        "established": established,
        "established_pct": HUNDRED.quantize(TENTH) - allocated_pct,
        "ipo_allocated_pct": allocated_pct,
        "single_ipo_wipeout_pct": (position / capital * HUNDRED).quantize(CENT, rounding=ROUND_HALF_UP),
        "round_trip_cost": round_trip,
        "round_trip_cost_pct": round_trip_pct,
        "warnings": warnings,
    }


def stress(established, ipo_allocated, scenarios=None):
    """Loss in money and percent under assumed shocks. Scenarios are assumptions, not forecasts."""
    established = _dec(established, "established")
    ipo_allocated = _dec(ipo_allocated, "ipo_allocated")
    total = established + ipo_allocated
    if total <= 0:
        raise ValueError("portfolio value must be greater than zero")
    rows = []
    for name, established_shock, ipo_shock in scenarios or DEFAULT_SCENARIOS:
        e_shock, i_shock = _dec(established_shock, "shock"), _dec(ipo_shock, "shock")
        if not (-100 <= e_shock <= 0 and -100 <= i_shock <= 0):
            raise ValueError("shocks must be between -100 and 0 percent")
        loss = (established * -e_shock / HUNDRED + ipo_allocated * -i_shock / HUNDRED).quantize(
            CENT, rounding=ROUND_HALF_UP)
        rows.append({
            "name": name,
            "established_shock_pct": e_shock,
            "ipo_shock_pct": i_shock,
            "loss": loss,
            "loss_pct": (loss / total * HUNDRED).quantize(CENT, rounding=ROUND_HALF_UP),
        })
    return rows


def _money(value, currency):
    return f"{value:,.2f} {currency}"


def render(capital, risk, horizon_years, n_ipo, fee_fixed=0, fee_pct=0, min_position=0,
           currency="USD", custom=None):
    """Markdown tables for the default grid, or for one custom (ipo_pct, cap_pct, established_cap_pct)."""
    if not CURRENCY.match(currency):
        raise ValueError("currency must be a 3-letter code such as USD")
    if custom is not None:
        ipo, cap, established_cap = custom
        for value, name in ((ipo, "ipo_pct"), (cap, "max_ipo_position_pct"), (established_cap, "max_established_position_pct")):
            _pct(value, name)
        opts = [{"label": "Custom", "ipo_pct": ipo, "max_ipo_position_pct": cap,
                 "max_established_position_pct": established_cap, "risk_used": "custom"}]
        level_line = "Custom split supplied by the investor."
        if horizon_years is not None:
            horizon = _dec(horizon_years, "horizon")
            if horizon < 0:
                raise ValueError("horizon must not be negative")
            if horizon < 1:
                level_line += " Horizon under 1 year: the desk's own grid would have no IPO sleeve at all."
            elif horizon < 3:
                level_line += " Horizon under 3 years: the desk's own grid would use the next lower risk level."
    else:
        opts = options(risk, horizon_years)
        used = opts[0]["risk_used"]
        level_line = f"Risk level used: {used}."
        if used != risk:
            level_line = (f"Risk level used: {used} (stepped down from {risk}: "
                          f"horizon of {float(horizon_years):g} years is under 3).")

    head = ("| Option | Established | IPO sleeve allocated | Each IPO position | "
            "Max per single established stock | One IPO pick going to zero costs | "
            "Round-trip fee per IPO position |\n|---|---|---|---|---|---|---|")
    main_rows, stress_rows, notes = [], [], []
    scenario_names, used_capital = None, None
    for opt in opts:
        a = allocate(capital, opt["ipo_pct"], n_ipo, opt["max_ipo_position_pct"],
                     fee_fixed=fee_fixed, fee_pct=fee_pct, min_position=min_position)
        used_capital = a["capital"]
        cap_money = (a["capital"] * _dec(opt["max_established_position_pct"], "cap") / HUNDRED).quantize(CENT)
        main_rows.append(
            f"| {opt['label']} | {_money(a['established'], currency)} = {a['established_pct']}% (calc) "
            f"| {_money(a['ipo_allocated'], currency)} = {a['ipo_allocated_pct']}% (calc) "
            f"| {_money(a['ipo_position'], currency)} x{a['ipo_positions']} (calc) "
            f"| {opt['max_established_position_pct']}% = {_money(cap_money, currency)} (calc) "
            f"| {a['single_ipo_wipeout_pct']}% of the portfolio (calc) "
            f"| {_money(a['round_trip_cost'], currency)} = {a['round_trip_cost_pct']}% (calc) |"
        )
        scenarios = stress(a["established"], a["ipo_allocated"])
        # The shocks are the desk's own assumptions: marked (rule), not (calc) or (est.).
        scenario_names = [
            f"{s['name']}: established {s['established_shock_pct']}%, IPO sleeve {s['ipo_shock_pct']}% (rule)"
            for s in scenarios
        ]
        stress_rows.append(
            f"| {opt['label']} | " + " | ".join(
                f"-{_money(s['loss'], currency)} = -{s['loss_pct']}% (calc)" for s in scenarios) + " |"
        )
        notes.extend(f"- {opt['label']}: {w}" for w in a["warnings"])

    # The report lint reads marks clause by clause, and a mark covers the numbers before it.
    out = [
        f"Inputs: capital {_money(used_capital, currency)}, IPO picks {n_ipo}, "
        f"fees {fee_fixed} fixed and {fee_pct}% per trade (input).",
        level_line,
        "The grid and the scenarios are desk heuristics: not facts, not forecasts, not personal advice.",
        "",
        head,
        *main_rows,
        "",
        "Stress (assumed shocks):",
        "| Option | " + " | ".join(scenario_names) + " |",
        "|---|" + "---|" * len(scenario_names),
        *stress_rows,
    ]
    if notes:
        out += ["", "Warnings:", *notes]
    out += ["", "Broad index funds are exempt from the single-stock cap: they are already diversified."]
    return "\n".join(out)


def main(argv=None):
    try:
        return _run(argv)
    except Exception as exc:    # last resort: one line, never a traceback or a half-printed table
        print(f"error: the sizing script failed ({type(exc).__name__}); no figures were produced", file=sys.stderr)
        return 3


def _run(argv=None):
    parser = argparse.ArgumentParser(description="Allocation options and IPO position sizes (heuristics).")
    parser.add_argument("--capital", required=True, help="amount to invest, e.g. 10000")
    parser.add_argument("--risk", choices=ORDER, help="risk tolerance for the default grid")
    parser.add_argument("--horizon", type=float, help="time horizon in years")
    parser.add_argument("--ipo-picks", type=int, required=True, help="number of IPO positions")
    parser.add_argument("--ipo-pct", type=float, help="custom IPO sleeve, percent of capital")
    parser.add_argument("--max-ipo-position", type=float, help="custom cap per IPO position, percent of capital")
    parser.add_argument("--max-established-position", type=float, default=8,
                        help="custom cap per single established stock, percent (default 8)")
    parser.add_argument("--fee-fixed", type=float, default=0, help="fixed commission per trade")
    parser.add_argument("--fee-pct", type=float, default=0, help="commission per trade, percent of trade value")
    parser.add_argument("--min-position", type=float, default=0, help="smallest sensible position in money")
    parser.add_argument("--currency", default="USD")
    args = parser.parse_args(argv)
    custom = None
    if args.ipo_pct is not None or args.max_ipo_position is not None:
        if args.ipo_pct is None or args.max_ipo_position is None:
            parser.error("--ipo-pct and --max-ipo-position must be given together")
        custom = (args.ipo_pct, args.max_ipo_position, args.max_established_position)
    elif args.risk is None:
        parser.error("give --risk, or --ipo-pct with --max-ipo-position")
    try:
        print(render(args.capital, args.risk, args.horizon, args.ipo_picks, fee_fixed=args.fee_fixed,
                     fee_pct=args.fee_pct, min_position=args.min_position, currency=args.currency,
                     custom=custom))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
