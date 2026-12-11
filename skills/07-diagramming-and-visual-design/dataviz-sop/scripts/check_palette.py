#!/usr/bin/env python3
"""Check a chart palette: WCAG contrast against the background, and how far apart
each pair of colours stays for normal vision and the three colour-vision deficiencies.

Standard library only. Run it; do not read it:

    python -I check_palette.py "#0072B2,#E69F00,#009E73" --bg "#FFFFFF"
    python -I check_palette.py "#0072B2,#E69F00,#009E73" --bg "#111111" --pairs all

Distances are OKLab Delta E x100. CVD simulation: Machado, Oliveira & Fernandes (2009),
severity 1.0, applied in linear RGB. Thresholds match the `dataviz` skill's validator:
  pair  : PASS if min CVD distance >= 8 and normal >= 15;
          WARN if min CVD distance is 6-8 (legal only with a second encoding: label,
          shape, dash, position); FAIL below 6 or normal < 15.
  marks : WCAG 1.4.11 needs >= 3:1 against the background for meaningful graphics.
  text  : WCAG 1.4.3 needs >= 4.5:1 (only checked with --text).
Exit code 1 if anything FAILs.
"""
import argparse
import itertools
import re
import sys

MACHADO = {
    "protan": ((0.152286, 1.052583, -0.204868),
               (0.114503, 0.786281, 0.099216),
               (-0.003882, -0.048116, 1.051998)),
    "deutan": ((0.367322, 0.860646, -0.227968),
               (0.280085, 0.672501, 0.047413),
               (-0.011820, 0.042940, 0.968881)),
    "tritan": ((1.255528, -0.076749, -0.178779),
               (-0.078411, 0.930809, 0.147602),
               (0.004733, 0.691367, 0.303900)),
}


def parse_hex(text):
    h = text.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ValueError(f"not a hex colour: {text!r}")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def linear_rgb(rgb):
    return tuple(to_linear(c) for c in rgb)


def luminance(rgb):
    r, g, b = linear_rgb(rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def simulate(lin, kind):
    if kind == "normal":
        return lin
    m = MACHADO[kind]
    out = tuple(sum(m[i][j] * lin[j] for j in range(3)) for i in range(3))
    return tuple(min(1.0, max(0.0, v)) for v in out)


def oklab(lin):
    r, g, b = lin
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (v ** (1 / 3) if v > 0 else 0.0 for v in (l, m, s))
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def delta_e(a, b, kind):
    pa, pb = oklab(simulate(linear_rgb(a), kind)), oklab(simulate(linear_rgb(b), kind))
    return 100 * sum((x - y) ** 2 for x, y in zip(pa, pb)) ** 0.5


def main():
    ap = argparse.ArgumentParser(description="Contrast + CVD separation check for a chart palette.")
    ap.add_argument("colors", help='comma-separated hex list in series order, e.g. "#0072B2,#E69F00"')
    ap.add_argument("--bg", default="#FFFFFF", help="chart background (default #FFFFFF)")
    ap.add_argument("--pairs", choices=("adjacent", "all"), default="adjacent",
                    help="adjacent = neighbours in series order (bars, stacks, lines); "
                         "all = every pair (scatter, maps, small multiples)")
    ap.add_argument("--text", action="store_true", help="also require 4.5:1 (colours used as text)")
    args = ap.parse_args()

    try:
        names = [c.strip() for c in args.colors.split(",") if c.strip()]
        cols = [parse_hex(c) for c in names]
        bg = parse_hex(args.bg)
    except ValueError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2

    failed = False
    need = 4.5 if args.text else 3.0
    print(f"Contrast vs background {args.bg} (need >= {need}:1)")
    for name, col in zip(names, cols):
        ratio = contrast(col, bg)
        verdict = "PASS" if ratio >= need else "FAIL"
        failed |= verdict == "FAIL"
        print(f"  {name:>9}  {ratio:5.2f}:1  {verdict}")

    if len(cols) > 1:
        pairs = (list(zip(range(len(cols)), range(1, len(cols)))) if args.pairs == "adjacent"
                 else list(itertools.combinations(range(len(cols)), 2)))
        print(f"\nPair separation, OKLab dE x100 ({args.pairs} pairs)")
        print(f"  {'pair':<21} normal protan deutan tritan  verdict")
        for i, j in pairs:
            d = {k: delta_e(cols[i], cols[j], k) for k in ("normal", "protan", "deutan", "tritan")}
            worst = min(d["protan"], d["deutan"], d["tritan"])
            if d["normal"] < 15 or worst < 6:
                verdict = "FAIL"
            elif worst < 8:
                verdict = "WARN (add a second encoding)"
            else:
                verdict = "PASS"
            failed |= verdict == "FAIL"
            label = f"{names[i]}-{names[j]}"
            print(f"  {label:<21} {d['normal']:6.1f} {d['protan']:6.1f} {d['deutan']:6.1f} "
                  f"{d['tritan']:6.1f}  {verdict}")

    print("\nRESULT:", "FAIL" if failed else "PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
