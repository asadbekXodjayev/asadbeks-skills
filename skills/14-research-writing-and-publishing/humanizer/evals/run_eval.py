#!/usr/bin/env python3
"""Score a labelled JSONL file with ai_check and print detection metrics.

Usage: python -I run_eval.py DATA.jsonl [--model PATH] [--by source-prefix-depth]
Lines: {"text", "label" (1 AI / 0 human, optional), "source"}.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location("ai_check", SCRIPTS / "ai_check.py")
ac = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ac)
spec_t = importlib.util.spec_from_file_location("train", SCRIPTS / "train.py")


def auroc(y, p):
    pairs = sorted(zip(p, y))
    pos = sum(y)
    neg = len(y) - pos
    if not pos or not neg:
        return float("nan")
    ranks = 0.0
    for i, (_, yi) in enumerate(pairs, 1):
        if yi:
            ranks += i
    return (ranks - pos * (pos + 1) / 2) / (pos * neg)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--model", default=str(SCRIPTS / "model.json"))
    ap.add_argument("--depth", type=int, default=1, help="how many ':' parts of source to group by")
    args = ap.parse_args()
    lex = ac.load_lexicon()
    model = json.loads(Path(args.model).read_text(encoding="utf-8"))
    rows = [json.loads(l) for l in Path(args.data).read_text(encoding="utf-8").splitlines() if l.strip()]
    groups = defaultdict(list)
    ys, ps = [], []
    for r in rows:
        res = ac.analyse(r["text"], lex, model, 0.5)
        p = res["ai_likelihood"] / 100
        lab = r.get("label")
        grp = ":".join(str(r.get("source", "?")).split(":")[: args.depth])
        groups[(grp, lab)].append((p, res["ai_share"] / 100))
        if lab is not None:
            ys.append(int(lab))
            ps.append(p)
    print(f"{'group':34} {'label':>5} {'n':>4} {'mean AI%':>8} {'>=50%':>6} {'>=85%':>6} {'share%':>6}")
    for (g, lab), v in sorted(groups.items(), key=lambda t: (str(t[0][0]), str(t[0][1]))):
        n = len(v)
        print(f"{g[:34]:34} {str(lab):>5} {n:>4} {100 * sum(p for p, _ in v) / n:8.1f} "
              f"{sum(p >= .5 for p, _ in v):6} {sum(p >= .85 for p, _ in v):6} {100 * sum(s for _, s in v) / n:6.1f}")
    if ys and 0 < sum(ys) < len(ys):
        print(f"AUROC = {auroc(ys, ps):.3f}  (n={len(ys)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
