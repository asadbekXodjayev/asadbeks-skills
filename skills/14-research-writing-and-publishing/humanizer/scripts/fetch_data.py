#!/usr/bin/env python3
"""Build a labelled human/AI training set from public Hugging Face datasets. Standard library only.

Usage:
  python -I fetch_data.py OUT.jsonl [--source coling|raid] [--per-cell 150] [--domains a,b,c]

Default source: COLING 2025 MGT (the English set of the GenAI detection task): human vs chat models
(GPT-4o, GPT-4, GPT-3.5, Llama 3, Mixtral, Cohere and others) across reddit, wikihow, outfox (student
essays), arxiv, wikipedia, eli5, yelp, cmv, writing prompts and peer reviews. Label 1 = AI.
--source raid: RAID (liamdugan/raid, Dugan et al. 2024), split "train", attack = none; its search index
is partial, so only abstracts, books, news and poetry are reachable.
Both use the public datasets-server API, no token needed. Rows are sampled evenly per domain.
Fresh text from current models is not in either set: add it yourself (detectors.md section 5).
Output lines: {"text", "label" (1 AI / 0 human), "source"}.
"""
from __future__ import annotations

import argparse
import json
import random
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://datasets-server.huggingface.co/"
AI_MODELS = ["gpt4", "chatgpt", "llama-chat", "mistral-chat", "cohere-chat", "mpt-chat"]


def get(path: str, **q) -> dict:
    url = API + path + "?" + urllib.parse.urlencode(q)
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "humanizer-skill-fetch/1.0"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(3 * (attempt + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            time.sleep(3 * (attempt + 1))
    raise RuntimeError("datasets-server kept failing for " + url)


def raid_cell(model: str, domain: str, n: int, rng: random.Random) -> list[dict]:
    where = f"\"attack\"='none' AND \"model\"='{model}' AND \"domain\"='{domain}'"
    if model != "human":
        where += " AND \"repetition_penalty\"='no'"
    first = get("filter", dataset="liamdugan/raid", config="raid", split="train", where=where, offset=0, length=1)
    total = first.get("num_rows_total", 0)
    if not total:
        return []
    out, seen = [], set()
    offsets = sorted(rng.sample(range(0, max(total - 100, 1)), k=min(4, max(1, total // 100))))
    for off in offsets:
        page = get("filter", dataset="liamdugan/raid", config="raid", split="train", where=where,
                   offset=off, length=100)
        rows = [r["row"] for r in page.get("rows", [])]
        rng.shuffle(rows)
        for r in rows:
            text = (r.get("generation") or "").strip()
            if len(text.split()) < 80 or r.get("source_id") in seen:
                continue
            seen.add(r.get("source_id"))
            out.append({"text": text, "label": 0 if model == "human" else 1,
                        "source": f"raid:{domain}:{model}"})
            if len(out) >= n:
                return out
        time.sleep(1.0)
    return out


COLING = "Jinyan1/COLING_2025_MGT_en"
# chat / instruction models only; base-model continuations (opt, flan, gpt-j...) are a different distribution
COLING_CHAT = ["gpt4o", "llama3-70b", "llama3-8b", "gemma2-9b", "gpt-4", "gpt4", "gpt-3.5-turbo", "chatGPT",
               "cohere", "text-davinci-003", "mixtral-8x7b", "llama2-70b-chat", "claude", "gemini"]
COLING_DOMAINS = ["reddit", "wikihow", "outfox", "arxiv", "wikipedia", "eli5", "yelp", "cmv", "wp", "peerread"]


def coling_rows(where: str, n: int, rng: random.Random, label: int, tag: str) -> list[dict]:
    first = get("filter", dataset=COLING, config="default", split="train", where=where, offset=0, length=1)
    total = first.get("num_rows_total", 0)
    out, seen = [], set()
    tries = 0
    while len(out) < n and total and tries < 8:
        tries += 1
        off = rng.randrange(0, max(total - 100, 1))
        page = get("filter", dataset=COLING, config="default", split="train", where=where, offset=off, length=100)
        for r in page.get("rows", []):
            row = r["row"]
            text = (row.get("text") or "").strip()
            key = text[:120]
            if len(text.split()) < 80 or key in seen:
                continue
            seen.add(key)
            out.append({"text": text, "label": label, "source": f"coling:{tag}:{row.get('model')}"})
            if len(out) >= n:
                break
        time.sleep(0.5)
    return out


def coling_domain(sub: str, n: int, rng: random.Random) -> list[dict]:
    """n human rows + up to n chat-model rows for one COLING sub_source."""
    human = coling_rows(f"\"sub_source\"='{sub}' AND \"model\"='human'", n, rng, 0, sub)
    models = []
    for m in COLING_CHAT:
        c = get("filter", dataset=COLING, config="default", split="train",
                where=f"\"sub_source\"='{sub}' AND \"model\"='{m}'", offset=0, length=1).get("num_rows_total", 0)
        if c:
            models.append(m)
    ai = []
    for m in models:
        ai += coling_rows(f"\"sub_source\"='{sub}' AND \"model\"='{m}'", max(1, n // len(models)), rng, 1, sub)
    return human + ai


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--source", choices=["raid", "coling"], default="coling")
    ap.add_argument("--per-cell", type=int, default=150, help="human rows per domain; AI rows are split across models")
    ap.add_argument("--domains", default=None, help="comma list; defaults per source")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    rows: list[dict] = []
    if args.source == "coling":
        for sub in (args.domains.split(",") if args.domains else COLING_DOMAINS):
            got = coling_domain(sub, args.per_cell, rng)
            print(f"{sub}: human {sum(1 - r['label'] for r in got)}, AI {sum(r['label'] for r in got)} "
                  f"({', '.join(sorted({r['source'].split(':')[-1] for r in got if r['label']}))})", flush=True)
            rows += got
        args.domains = ""
    for domain in (args.domains or ("abstracts,books,news" if args.source == "raid" else "")).split(","):
        if not domain:
            continue
        human = raid_cell("human", domain, args.per_cell, rng)
        print(f"{domain}: human {len(human)}", flush=True)
        rows += human
        per_model = max(1, args.per_cell // len(AI_MODELS))
        for m in AI_MODELS:
            got = raid_cell(m, domain, per_model, rng)
            print(f"{domain}: {m} {len(got)}", flush=True)
            rows += got
    with open(args.out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} rows to {args.out} (AI {sum(r['label'] for r in rows)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
