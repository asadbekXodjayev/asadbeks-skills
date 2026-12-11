#!/usr/bin/env python3
"""Score humanizer rewrites: before/after table for every ID.orig.txt + ID.new.txt pair in a folder.

Usage: python -I humanize_eval.py DIR [--tmr | --deep] [--json]
  --tmr   also run the trained classifier only (deep_check.mjs --only tmr; fast)
  --deep  run all model views, as ai_check.py --deep does (classifier, predictability, Turnitin-style)
  Both need the optional Node setup; texts are judged on the pattern score alone, with a note, if it is missing.
Pass condition per text (SKILL.md HUMANIZE step 5 and rewrite-rules.md section 1.4): AI likelihood <= 20%,
AI-like share <= 15%, TMR under 50% (--tmr) or at most one of the three methods saying AI (--deep),
no missing facts, length within +-12% (ratio 0.88-1.12).
Exit code 1 if any text fails, so it can be used as a gate.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location("ai_check", SCRIPTS / "ai_check.py")
ac = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ac)


def tmr(path: Path) -> tuple[float | None, str]:
    """(score, "") or (None, reason it could not run)."""
    node = shutil.which("node")
    if not node:
        return None, "node not found"
    try:
        out = subprocess.run([node, str(SCRIPTS / "deep_check.mjs"), str(path), "--json", "--only", "tmr"],
                             capture_output=True, text=True, timeout=300, encoding="utf-8")
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, f"deep_check failed: {e.__class__.__name__}"
    if out.returncode != 0:
        return None, (out.stderr.strip().splitlines() or ["deep_check failed"])[0][:120]
    try:
        return float(json.loads(out.stdout)["tmr"]["p_ai"]), ""
    except (ValueError, KeyError, TypeError):
        return None, "deep_check printed no score"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--tmr", action="store_true")
    ap.add_argument("--deep", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    root = Path(args.dir)
    lex, model = ac.load_lexicon(), ac.load_model()
    rows, tmr_notes = [], set()
    for orig in sorted(root.glob("*.orig.txt")):
        new = orig.with_name(orig.name.replace(".orig.txt", ".new.txt"))
        if not new.exists():
            continue
        old_t, new_t = ac.read_input(str(orig)), ac.read_input(str(new))
        c = ac.compare(old_t, new_t, lex, model, 0.5)
        words_before, words_after = c["before"]["words"], c["after"]["words"]
        row = {
            "id": orig.name[: -len(".orig.txt")],
            "p_before": c["before"]["ai_likelihood"] / 100, "p_after": c["after"]["ai_likelihood"] / 100,
            "share_before": c["before"]["ai_share"] / 100, "share_after": c["after"]["ai_share"] / 100,
            "len_ratio": words_after / max(words_before, 1),
            "missing": sum(len(v) for v in c["missing_facts"].values()),
            "missing_detail": c["missing_facts"], "added_numbers": c["added_numbers"],
        }
        if args.tmr and not args.deep:
            (row["tmr_before"], e1), (row["tmr_after"], e2) = tmr(orig), tmr(new)
            if e1 or e2:
                tmr_notes.add(e1 or e2)
        if args.deep:
            ac.add_deep(c["before"], old_t)
            ac.add_deep(c["after"], new_t)
            for side in ("before", "after"):
                d = c[side]
                if d["model_score"] is None:
                    tmr_notes.add(d["deep_error"])
                    continue
                row[f"tmr_{side}"] = d["model_score"] / 100
                row[f"pred_{side}"] = d.get("predictable", {}).get("score", 0) / 100 if "score" in d.get("predictable", {}) else None
                row[f"votes_{side}"] = d["votes"]
                if d.get("methods", 3) < 3:
                    tmr_notes.add("predictability: " + d.get("predictable", {}).get("error", "no score")
                                  + "; votes are out of 2 for these texts")
                row[f"comb_{side}"] = d["combined"] / 100
        ok = (row["p_after"] <= 0.20 and row["share_after"] <= 0.15 and not row["missing"]
              and 0.88 <= row["len_ratio"] <= 1.12)
        if args.deep and row.get("votes_after") is not None:
            ok = ok and row["votes_after"] <= 1
        elif args.tmr and row.get("tmr_after") is not None:
            ok = ok and row["tmr_after"] < 0.50
        row["pass"] = ok
        rows.append(row)
    if not rows:
        print("No ID.orig.txt / ID.new.txt pairs found.")
        return 1
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return 0 if all(r["pass"] for r in rows) else 1
    for note in sorted(tmr_notes):
        print(f"Note: model views not scored for some texts ({note}); they were judged on the pattern score only.")

    def pct(x):
        return "  -" if x is None else f"{round(100 * x):3d}"

    models = args.tmr or args.deep
    head = (f"{'id':6} {'pattern':>11} {'share':>11}" + (f" {'TMR':>11}" if models else "")
            + (f" {'predict':>11} {'votes':>5}" if args.deep else "") + "  len  miss  pass")
    print(head)
    for r in rows:
        line = (f"{r['id']:6} {pct(r['p_before'])}->{pct(r['p_after'])}% {pct(r['share_before'])}->"
                f"{pct(r['share_after'])}%")
        if models:
            line += f" {pct(r.get('tmr_before'))}->{pct(r.get('tmr_after'))}%"
        if args.deep:
            vb, va = r.get("votes_before"), r.get("votes_after")
            line += f" {pct(r.get('pred_before'))}->{pct(r.get('pred_after'))}% {'-' if vb is None else vb}->{'-' if va is None else va}"
        line += f" {r['len_ratio']:5.2f} {r['missing']:4d}  {'yes' if r['pass'] else 'no'}"
        print(line)
        if r["missing"]:
            print(f"       missing: {r['missing_detail']}")
        if r["added_numbers"]:
            print(f"       new numbers: {r['added_numbers']}")
    n = len(rows)

    def mean(k):
        vals = [r[k] for r in rows if r.get(k) is not None]
        return sum(vals) / len(vals) if vals else None

    print(f"\n{n} texts. Mean pattern {pct(mean('p_before'))}% -> {pct(mean('p_after'))}%; "
          f"share {pct(mean('share_before'))}% -> {pct(mean('share_after'))}%"
          + (f"; TMR {pct(mean('tmr_before'))}% -> {pct(mean('tmr_after'))}%" if models else "")
          + (f"; predictability {pct(mean('pred_before'))}% -> {pct(mean('pred_after'))}%" if args.deep else "")
          + f". Pass: {sum(r['pass'] for r in rows)}/{n}. Facts intact: {sum(not r['missing'] for r in rows)}/{n}.")
    if models:
        below = sum(1 for r in rows if r.get("tmr_after") is not None and r["tmr_after"] < 0.5)
        print(f"TMR under 50% after rewrite: {below}/{n}")
    if args.deep:
        for v in range(4):
            print(f"  methods saying AI = {v}: before {sum(r.get('votes_before') == v for r in rows)}, "
                  f"after {sum(r.get('votes_after') == v for r in rows)}")
    return 0 if all(r["pass"] for r in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
