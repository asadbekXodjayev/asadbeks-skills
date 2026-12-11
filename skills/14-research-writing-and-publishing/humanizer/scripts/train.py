#!/usr/bin/env python3
"""Re-calibrate ai_check's model.json from labelled text. Standard library only.

Usage:
  python -I train.py DATA.jsonl [DATA2.jsonl ...] [--out model.json] [--seed 7]

Each JSONL line: {"text": "...", "label": 0 or 1, "source": "optional domain/generator tag"}
label 1 = AI-written, 0 = human-written. Aim for 2,000+ documents, balanced, several domains.
Prints held-out AUROC, accuracy and false-positive rates, then writes the model.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("ai_check", HERE / "ai_check.py")
ac = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ac)

DOC_FEATURES = list(ac.FEATURE_LABELS.keys())
SENT_FEATURES = list(ac.sentence_vector(ac.sentence_signals("x", ac.load_lexicon())).keys())

# Weight signs fixed where the literature and the per-genre data agree (+1 pushes AI, -1 pushes human).
# Without this, correlated features flip sign (short sentences came out "AI" because burstiness took the
# effect), and the humanizer is then punished for following its own rules. Contractions (as common or
# more common in human text in all 10 COLING genres) and first person (more common in 9 of 10, reddit the
# exception) are fixed too; left free they came out "AI" from the first-person prompts of the fresh
# Claude samples. Era-dependent features (second person, em dashes, nominalisations) stay free.
SIGNS = {
    "lex_strong": 1, "lex_moderate": 1, "phrases": 1, "transition": 1, "participle": 1, "tricolon": 1,
    "vague": 1, "markdown": 1, "sent_len_cv": -1, "para_len_cv": -1, "short_sent": -1, "question": -1,
    "epistemic": -1, "informal": -1, "paren_semicolon": -1, "contractions": -1, "first_person": -1,
    "strong": 1, "moderate": 1, "paren": -1, "len_short": -1,
}


def load(paths: list[str], max_words: int) -> list[dict]:
    seen, out = set(), []
    for p in paths:
        for line in Path(p).read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            t = " ".join(str(r["text"]).split(" ")[:max_words]).strip()
            key = t[:200]
            if len(t.split()) < 60 or key in seen:
                continue
            seen.add(key)
            out.append({"text": t, "label": int(r["label"]), "source": r.get("source", Path(p).stem)})
    return out


def domain_of(source: str) -> str:
    parts = source.split(":")
    return parts[1] if parts[0] in ("raid", "coling") and len(parts) > 1 else parts[0]


def build_vocab(recs: list[dict], min_df: int = 20, min_domains: int = 4, max_words: int = 6000) -> dict:
    """Domain-stratified log-odds of a word appearing in AI vs human documents."""
    by_dom: dict[tuple[str, int], list[dict]] = {}
    for r in recs:
        by_dom.setdefault((r["domain"], r["label"]), []).append(r)
    df_total: dict[str, int] = {}
    doms: dict[str, set] = {}
    rate = {0: {}, 1: {}}
    n_dom = {0: 0, 1: 0}
    for (dom, lab), rs in by_dom.items():
        n_dom[lab] += 1
        counts: dict[str, int] = {}
        for r in rs:
            for w in r["vocab_set"]:
                counts[w] = counts.get(w, 0) + 1
        for w, c in counts.items():
            rate[lab][w] = rate[lab].get(w, 0.0) + c / len(rs)
            df_total[w] = df_total.get(w, 0) + c
            doms.setdefault(w, set()).add(dom)
    all_domains = {d for d, _ in by_dom}
    min_domains = min(min_domains, max(1, len(all_domains) - 1))
    eps = 0.003
    vocab = {}
    for w, df in df_total.items():
        if df < min_df or len(doms[w]) < min_domains or not w.isalpha() or len(w) < 2:
            continue
        ra = rate[1].get(w, 0.0) / max(n_dom[1], 1)
        rh = rate[0].get(w, 0.0) / max(n_dom[0], 1)
        lo = math.log((ra + eps) / (rh + eps))
        lo *= df / (df + 30)
        lo = max(-3.0, min(3.0, lo))
        if abs(lo) >= 0.15:
            vocab[w] = round(lo, 3)
    top = sorted(vocab.items(), key=lambda t: -abs(t[1]))[:max_words]
    return dict(top)


def auroc(y: list[int], p: list[float]) -> float:
    pairs = sorted(zip(p, y))
    pos = sum(y)
    neg = len(y) - pos
    if not pos or not neg:
        return float("nan")
    rank_sum, i = 0.0, 0
    while i < len(pairs):
        j = i
        while j + 1 < len(pairs) and pairs[j + 1][0] == pairs[i][0]:
            j += 1
        avg = (i + j) / 2 + 1
        rank_sum += avg * sum(1 for k in range(i, j + 1) if pairs[k][1] == 1)
        i = j + 1
    return (rank_sum - pos * (pos + 1) / 2) / (pos * neg)


def fit_lr(X: list[list[float]], y: list[int], l2: float, iters: int, lr: float = 0.05,
           signs: list[int] | None = None) -> tuple[float, list[float]]:
    """Full-batch Adam on L2 logistic loss; signs[j] = +1/-1 keeps w[j] >= 0 / <= 0 (projected)."""
    d = len(X[0])
    signs = signs or [0] * d
    w, b = [0.0] * d, 0.0
    m, v = [0.0] * (d + 1), [0.0] * (d + 1)
    n = len(X)
    for t in range(1, iters + 1):
        g = [0.0] * d
        gb = 0.0
        for xi, yi in zip(X, y):
            z = b + sum(wj * xj for wj, xj in zip(w, xi))
            e = ac._sigmoid(z) - yi
            gb += e
            for j in range(d):
                g[j] += e * xi[j]
        grads = [gj / n + l2 * wj for gj, wj in zip(g, w)] + [gb / n]
        params = w + [b]
        for j in range(d + 1):
            m[j] = 0.9 * m[j] + 0.1 * grads[j]
            v[j] = 0.999 * v[j] + 0.001 * grads[j] ** 2
            mh, vh = m[j] / (1 - 0.9 ** t), v[j] / (1 - 0.999 ** t)
            params[j] -= lr * mh / (math.sqrt(vh) + 1e-8)
        w = [max(wj, 0.0) if s > 0 else min(wj, 0.0) if s < 0 else wj for wj, s in zip(params[:d], signs)]
        b = params[d]
    return b, w


def logloss(y, p):
    return -sum(math.log(max(pi if yi else 1 - pi, 1e-9)) for yi, pi in zip(y, p)) / len(y)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("data", nargs="+")
    ap.add_argument("--out", default=str(HERE / "model.json"))
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--max-words", type=int, default=700)
    ap.add_argument("--l2", type=float, default=0.01)
    ap.add_argument("--iters", type=int, default=400)
    ap.add_argument("--doc-weight", type=float, default=0.3)
    ap.add_argument("--upweight", action="append", default=[],
                    help="SOURCE_PREFIX=N: repeat matching training rows N times (e.g. claude-train=4)")
    ap.add_argument("--drop", default="", help="comma list of document features to leave out")
    args = ap.parse_args()
    drop = {f for f in args.drop.split(",") if f}
    if drop - set(DOC_FEATURES):
        ap.error(f"--drop: unknown feature(s) {sorted(drop - set(DOC_FEATURES))}; choose from {DOC_FEATURES}")
    features = [f for f in DOC_FEATURES if f not in drop]

    lex = ac.load_lexicon()
    recs = load(args.data, args.max_words)
    random.Random(args.seed).shuffle(recs)
    print(f"documents: {len(recs)}  (AI {sum(r['label'] for r in recs)}, human {sum(1 - r['label'] for r in recs)})")

    for r in recs:
        sents = ac.split_text(r["text"])
        sigs = [ac.sentence_signals(s["text"], lex) for s in sents]
        r["sigs"] = sigs
        r["feats"] = ac.doc_features(sents, sigs, r["text"])
        r["domain"] = domain_of(r["source"])
        r["vocab_set"] = {t for sg in sigs for t in sg["tokens"]}

    n = len(recs)
    train, val, test = recs[: int(.7 * n)], recs[int(.7 * n): int(.85 * n)], recs[int(.85 * n):]

    # learned word model: cross-fitted on train (5 folds) so the combiner does not over-trust it
    k = 5
    for f in range(k):
        held = train[f::k]
        rest = [r for i, r in enumerate(train) if i % k != f]
        vf = build_vocab(rest)
        for r in held:
            ac.apply_word_model(r["sigs"], r["feats"], vf)
    vocab = build_vocab(train)
    for r in val + test:
        ac.apply_word_model(r["sigs"], r["feats"], vocab)
    print(f"word model: {len(vocab)} words; most AI-leaning:",
          ", ".join(w for w, _ in sorted(vocab.items(), key=lambda t: -t[1])[:25]))
    print("most human-leaning:", ", ".join(w for w, _ in sorted(vocab.items(), key=lambda t: t[1])[:25]))
    for r in recs:
        r["svecs"] = [ac.sentence_vector(sg) for sg in r["sigs"] if sg["n_words"] >= 4]
    for spec_w in args.upweight:
        prefix, times = spec_w.rsplit("=", 1)
        extra = [r for r in train if r["source"].startswith(prefix)] * (int(times) - 1)
        train = train + extra
        print(f"upweight {prefix} x{times}: +{len(extra)} training rows")

    # standardisation stats + floor/cap (1st/99th percentile) from train, so outliers never extrapolate
    spec = {}
    for f in features:
        xs = sorted(r["feats"][f] for r in train if r["feats"].get(f) is not None)
        if not xs:
            spec[f] = {"mean": 0.0, "std": 1.0, "cap": 0.0, "floor": 0.0}
            continue
        cap, floor = xs[int(.99 * (len(xs) - 1))], xs[int(.01 * (len(xs) - 1))]
        if cap <= floor:  # rare feature (>99% zeros): percentiles would make it a constant and switch it off
            cap, floor = xs[-1], xs[0]
        xs = [min(max(x, floor), cap) for x in xs]
        mu = sum(xs) / len(xs)
        sd = math.sqrt(sum((x - mu) ** 2 for x in xs) / len(xs)) or 1.0
        spec[f] = {"mean": mu, "std": sd, "cap": cap, "floor": floor}

    def row(r):
        out = []
        for f in features:
            x = r["feats"].get(f)
            out.append(0.0 if x is None else
                       (min(max(x, spec[f]["floor"]), spec[f]["cap"]) - spec[f]["mean"]) / spec[f]["std"])
        return out

    Xtr, ytr = [row(r) for r in train], [r["label"] for r in train]
    b, w = fit_lr(Xtr, ytr, args.l2, args.iters, signs=[SIGNS.get(f, 0) for f in features])
    for f, wf in zip(features, w):
        spec[f]["w"] = wf

    def predict(rs, temp):
        return [ac._sigmoid(temp * (b + sum(wj * xj for wj, xj in zip(w, row(r))))) for r in rs]

    # temperature on validation
    yv = [r["label"] for r in val]
    temp = min((t / 20 for t in range(4, 41)), key=lambda t: logloss(yv, predict(val, t)))

    def report(name, rs):
        y = [r["label"] for r in rs]
        p = predict(rs, temp)
        acc = sum((pi >= .5) == yi for pi, yi in zip(p, y)) / len(y)
        hum = [pi for pi, yi in zip(p, y) if yi == 0]
        ai = [pi for pi, yi in zip(p, y) if yi == 1]
        fpr = sum(pi >= .5 for pi in hum) / max(len(hum), 1)
        fpr85 = sum(pi >= .85 for pi in hum) / max(len(hum), 1)
        tpr = sum(pi >= .5 for pi in ai) / max(len(ai), 1)
        print(f"{name:6} n={len(rs):5}  AUROC={auroc(y, p):.3f}  acc={acc:.3f}  TPR@0.5={tpr:.3f}  "
              f"FPR@0.5={fpr:.3f}  FPR@0.85={fpr85:.3f}")
        if name == "test":
            for cut in (0.35, 0.5, 0.65, 0.85):
                fp = sum(pi >= cut for pi in hum) / max(len(hum), 1)
                tp = sum(pi >= cut for pi in ai) / max(len(ai), 1)
                print(f"         cut {cut:.2f}: human flagged {fp:.3f}, AI caught {tp:.3f}")
        return {"auroc": round(auroc(y, p), 4), "acc": round(acc, 4), "fpr_50": round(fpr, 4), "tpr_50": round(tpr, 4)}

    metrics = {"train": report("train", train), "val": report("val", val), "test": report("test", test)}
    by_src = {}
    for r in test:
        by_src.setdefault(r["source"], []).append(r)
    print("test by source:")
    for s, rs in sorted(by_src.items()):
        y = [r["label"] for r in rs]
        p = predict(rs, temp)
        acc = sum((pi >= .5) == yi for pi, yi in zip(p, y)) / len(y)
        a = auroc(y, p)
        print(f"  {s[:40]:40} n={len(rs):4}  acc={acc:.3f}  AUROC={'n/a' if a != a else f'{a:.3f}'}")

    # sentence model: local features, weak labels from the parent document
    Xs, ys = [], []
    for r in train:
        for sv in r["svecs"]:
            Xs.append([sv[k] for k in SENT_FEATURES])
            ys.append(r["label"])
    if len(Xs) > 60000:
        idx = random.Random(args.seed).sample(range(len(Xs)), 60000)
        Xs, ys = [Xs[i] for i in idx], [ys[i] for i in idx]
    sb, sw = fit_lr(Xs, ys, args.l2, max(200, args.iters // 2), signs=[SIGNS.get(k, 0) for k in SENT_FEATURES])
    print(f"sentence model fitted on {len(Xs)} sentences")

    ranked = sorted(zip(features, w), key=lambda t: -abs(t[1]))
    print("doc weights (standardised):", ", ".join(f"{f}={wf:+.2f}" for f, wf in ranked))
    print("sentence weights:", ", ".join(f"{k}={v:+.2f}" for k, v in zip(SENT_FEATURES, sw)), f"bias={sb:+.2f}")

    model = {
        "meta": {"version": "trained", "documents": n, "sources": sorted(by_src), "metrics": metrics,
                 "temperature": temp, "data": [Path(p).name for p in args.data]},
        "doc": {"bias": b, "temperature": temp,
                "features": {f: {k: round(v, 5) for k, v in spec[f].items()} for f in features}},
        "sentence": {"bias": round(sb, 4), "doc_weight": args.doc_weight,
                     "weights": {k: round(v, 4) for k, v in zip(SENT_FEATURES, sw)}},
        "vocab": vocab,
    }
    Path(args.out).write_text(json.dumps(model, indent=1), encoding="utf-8")
    print("wrote", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
