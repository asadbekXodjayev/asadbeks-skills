"""Calibrate the predictability view of deep_check.mjs (scripts/lm_model.json). Standard library only.

  1. python -I fit_lm.py prepare DATA.jsonl SENTS.jsonl
        DATA lines: {"text", "label": 1 AI / 0 human, ...}; writes the same records with "sentences"
        split exactly as ai_check.py splits them.
  2. node ../scripts/deep_check.mjs --calibrate SENTS.jsonl FEATS.jsonl [--lm repo#file] [--observer repo#file|none]
        one forward pass of the language model per text; ~1 s per text on a laptop CPU.
  3. python -I fit_lm.py fit CAL_FEATS.jsonl [--test TEST_FEATS.jsonl] [--feats fdg,burst_sd] [--write]
        prints per-feature AUROC and the fitted model's AUROC and false-positive rates; --write updates
        ../scripts/lm_model.json (model name, repo and file are kept).

Keep the calibration texts apart from the test texts. Numbers to beat and the current recipe: README.md.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CFG = HERE.parent / "scripts" / "lm_model.json"
ALL_FEATS = ["loglik", "logrank", "entropy", "fdg", "burst_sd", "top10", "bino"]


def read_jsonl(p: str) -> list[dict]:
    return [json.loads(line) for line in open(p, encoding="utf-8") if line.strip()]


def sigmoid(z: float) -> float:
    return 1 / (1 + math.exp(-z)) if z >= 0 else math.exp(z) / (1 + math.exp(z))


def auroc(pos: list[float], neg: list[float]) -> float | None:
    if not pos or not neg:
        return None
    pairs = sorted([(v, 1) for v in pos] + [(v, 0) for v in neg])
    rank_sum, i = 0.0, 0
    while i < len(pairs):
        j = i
        while j < len(pairs) and pairs[j][0] == pairs[i][0]:
            j += 1
        rank_sum += sum((i + j + 1) / 2 for k in range(i, j) if pairs[k][1] == 1)
        i = j
    return (rank_sum - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def fit(rows: list[dict], feats: list[str], l2: float = 0.01, steps: int = 4000, lr: float = 0.1) -> dict:
    mu = {f: sum(r[f] for r in rows) / len(rows) for f in feats}
    sd = {f: (sum((r[f] - mu[f]) ** 2 for r in rows) / len(rows)) ** .5 or 1.0 for f in feats}
    X = [[(r[f] - mu[f]) / sd[f] for f in feats] for r in rows]
    y = [r["label"] for r in rows]
    w, b = [0.0] * len(feats), 0.0
    for _ in range(steps):
        gw, gb = [0.0] * len(feats), 0.0
        for x, t in zip(X, y):
            p = sigmoid(b + sum(wi * xi for wi, xi in zip(w, x)))
            for k, xk in enumerate(x):
                gw[k] += (p - t) * xk
            gb += p - t
        w = [wi - lr * (g / len(X) + l2 * wi) for wi, g in zip(w, gw)]
        b -= lr * gb / len(X)
    return {"feats": feats, "mu": mu, "sd": sd, "w": w, "b": b}


def prob(m: dict, r: dict) -> float:
    return sigmoid(m["b"] + sum(w * (r[f] - m["mu"][f]) / m["sd"][f] for f, w in zip(m["feats"], m["w"])))


def rates(m: dict, rows: list[dict], name: str) -> None:
    ps = [(prob(m, r), r["label"]) for r in rows]
    pos, neg = [p for p, l in ps if l == 1], [p for p, l in ps if l == 0]
    if not pos or not neg:
        return
    print(f"  {name}: AUROC {auroc(pos, neg):.3f}   at 50%: AI caught {sum(p >= .5 for p in pos)}/{len(pos)}, "
          f"human flagged {sum(p >= .5 for p in neg)}/{len(neg)}")


def sentence_threshold(rows: list[dict], q: float = 0.90) -> float:
    """Score above which only (1 - q) of the words in human calibration sentences fall."""
    sc = sorted((s, w) for r in rows if r["label"] == 0 for w, s in ((x[0], x[1]) for x in r.get("sent", [])))
    total = sum(w for _, w in sc)
    acc = 0.0
    for s, w in sc:
        acc += w
        if acc >= q * total:
            return s
    return sc[-1][0] if sc else 0.0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    pp = sub.add_parser("prepare")
    pp.add_argument("data")
    pp.add_argument("out")
    fp = sub.add_parser("fit")
    fp.add_argument("cal")
    fp.add_argument("--test")
    fp.add_argument("--feats", default="")
    fp.add_argument("--write", action="store_true")
    a = ap.parse_args()

    if a.cmd == "prepare":
        sys.path.insert(0, str(HERE.parent / "scripts"))
        from ai_check import split_text, tamper_check  # noqa: E402
        with open(a.out, "w", encoding="utf-8") as fh:
            for r in read_jsonl(a.data):
                r["sentences"] = [s["text"] for s in split_text(tamper_check(r.pop("text"))[0])]
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        return 0

    cal = [r for r in read_jsonl(a.cal) if r.get("n_tok", 0) >= 20]
    test = [r for r in read_jsonl(a.test) if r.get("n_tok", 0) >= 20] if a.test else []
    avail = [f for f in ALL_FEATS if cal and cal[0].get(f) is not None]
    print(f"calibration {len(cal)} texts ({sum(r['label'] for r in cal)} AI)" + (f", test {len(test)}" if test else ""))
    if not (any(r["label"] for r in cal) and not all(r["label"] for r in cal)):
        ap.error("the calibration file needs both AI (1) and human (0) texts")
    for f in avail:
        c = auroc([r[f] for r in cal if r["label"]], [r[f] for r in cal if not r["label"]])
        t = auroc([r[f] for r in test if r["label"]], [r[f] for r in test if not r["label"]]) if test else None
        print(f"  {f:9s} AUROC cal {c:.3f}" + (f"  test {t:.3f}" if t is not None else ""))
    feats = [f for f in a.feats.split(",") if f] or ["fdg", "burst_sd"]
    unknown = [f for f in feats if f not in avail]
    if unknown:
        ap.error(f"features not in the file: {unknown}; available: {avail}")
    m = fit(cal, feats)
    print(f"model {feats}: weights {[round(x, 3) for x in m['w']]}, bias {m['b']:.3f}")
    rates(m, cal, "calibration")
    if test:
        rates(m, test, "test")
    thr = sentence_threshold(cal)
    print(f"sentence threshold (90th percentile of human sentence scores): {thr:.3f}")
    if a.write:
        cfg = json.loads(CFG.read_text(encoding="utf-8"))
        # The features only mean something for the models that produced them: copy those models into the
        # config, and refuse a file that mixes setups.
        ids = {json.dumps(r.get("lm"), sort_keys=True) for r in cal}
        if len(ids) > 1:
            ap.error("the calibration file mixes model setups; re-run deep_check.mjs --calibrate with one setup")
        lm = cal[0].get("lm")
        if lm:
            cfg.update({"repo": lm["repo"], "file": lm.get("file"), "observer": lm.get("observer")})
            if cfg.get("file") is None:
                cfg.pop("file")
        else:
            print("warning: the features file does not name its models; assuming the ones in lm_model.json")
        cfg.update({"feats": feats, "mu": m["mu"], "sd": m["sd"], "w": m["w"], "b": m["b"], "sentence_threshold": thr})
        CFG.write_text(json.dumps(cfg, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {CFG}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
