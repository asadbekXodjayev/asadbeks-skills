#!/usr/bin/env python3
"""ai_check - score English text for AI-writing tells. Standard library only.

Usage (run with `python -I`, or `python3 -I` on macOS/Linux):
  ai_check.py FILE                     report: AI likelihood, AI-like share, flagged sentences
  ai_check.py -                        same, text from stdin
  ai_check.py FILE --json              machine-readable result
  ai_check.py FILE --facts             numbers, names, quotes, citations, links in the text
  ai_check.py --compare OLD NEW        before/after scores + facts that went missing + length ratio
  add --deep to either form            also run the model views (deep_check.mjs): a trained classifier, a
                                       predictability (perplexity) check and Turnitin-style windows, plus a
                                       combined verdict; falls back to the pattern score if they are not set up
Options: --threshold 0.5 (sentence flag cut-off), --top 12 (sentences listed in the report)

The score is an estimate from surface features (word choice, stock phrases, rhythm,
punctuation, structure), calibrated on labelled human/AI text. It is not proof.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MIN_WORDS = 80  # below this, results are low-confidence

# ---------------------------------------------------------------- resources

def _variants(word: str) -> set[str]:
    """Cheap inflection set for a lexicon base word."""
    w = word.lower()
    out = {w, w + "s", w + "es", w + "ed", w + "d", w + "ing", w + "ly"}
    if w.endswith("e"):
        out |= {w[:-1] + "ing", w[:-1] + "ed"}
    if w.endswith("y"):
        out |= {w[:-1] + "ies", w[:-1] + "ied", w[:-1] + "ily"}
    if w.endswith("al"):
        out.add(w + "ly")
    return out


def load_lexicon() -> dict:
    lex = json.loads((HERE / "lexicon.json").read_text(encoding="utf-8"))
    words: dict[str, tuple[str, str]] = {}  # form -> (tier, base)
    for tier in ("strong", "moderate"):
        for base in lex["words"][tier]:
            if " " in base or "-" in base:
                continue  # multiword entries are matched as phrases below
            for form in _variants(base):
                words.setdefault(form, (tier, base))
    multi = []
    for tier in ("strong", "moderate"):
        for base in lex["words"][tier]:
            if " " in base or "-" in base:
                multi.append((tier, base, re.compile(r"\b" + re.escape(base.lower()) + r"\b")))
    phrases = [(p["label"], p["weight"], re.compile(p["re"], re.I)) for p in lex["phrases"]]
    lex["_words"] = words
    lex["_multi"] = multi
    lex["_phrases"] = phrases
    lex["_transitions"] = sorted((t.lower() for t in lex["transitions"]), key=len, reverse=True)
    lex["_participle"] = re.compile(
        r",\s+(?:thereby\s+|thus\s+|further\s+)?(" + "|".join(lex["participles"]) + r")\b", re.I)
    lex["_vague"] = re.compile(r"\b(" + "|".join(lex["vague_attribution"]) + r")\b", re.I)
    lex["_informal"] = set(w.lower() for w in lex["informal"])
    return lex


def load_model() -> dict:
    return json.loads((HERE / "model.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- text units

ABBREV = ["mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "vs", "etc", "e.g", "i.e", "u.s", "u.k",
          "a.m", "p.m", "inc", "ltd", "co", "fig", "no", "vol", "approx", "cf", "al", "jan", "feb",
          "mar", "apr", "jun", "jul", "aug", "sep", "sept", "oct", "nov", "dec", "ph.d", "mt", "gen"]
_ABBR_RE = re.compile(r"\b(" + "|".join(re.escape(a) for a in ABBREV) + r")\.", re.I)
_SENT_SPLIT = re.compile(r"(?<=[.!?…])[\"'”’)\]]*\s+(?=[\"'“‘(\[]?[A-Z0-9])")
_BULLET = re.compile(r"^\s*(?:[-*•▪◦–]|\d{1,2}[.)]|#{1,6})\s+")
WORD_RE = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*")
CONTRACTION_RE = re.compile(
    r"\b(?:[A-Za-z]+n['’]t|[A-Za-z]+['’](?:re|ve|ll|m|d)|(?:it|that|there|what|he|she|who|here|where|let|how)['’]s)\b",
    re.I)
FIRST_PERSON = {"i", "me", "my", "mine", "myself"}
SECOND_PERSON = {"you", "your", "yours", "yourself", "yourselves"}
MODALS = {"can", "could", "may", "might", "must", "should", "would", "will", "shall"}
EPISTEMIC_RE = re.compile(
    r"\b(?:i think|i believe|i guess|i suppose|i feel like|i doubt|i'?m not sure|in my (?:view|opinion|experience)"
    r"|probably|maybe|perhaps|apparently|kind of|sort of|seems? to|i reckon)\b", re.I)
PASSIVE_RE = re.compile(r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?\w+(?:ed|en)\b(?!\s+by\b)", re.I)
NOT_PARTICIPLE = {"during", "according", "regarding", "including", "nothing", "something", "everything", "anything",
                  "morning", "evening", "king", "thing", "spring", "string", "ceiling", "wedding", "sibling", "darling"}
ING_OPENER_RE = re.compile(r"^[\"'“(]?([A-Z][a-z]+ing)\b[^,.;:!?]{0,80},")
EMDASH_RE = re.compile(r"—|(?<=\w) – (?=\w)|(?<=\w)--(?=\w)|(?<=\w) -- (?=\w)")
# "A, B and C". The middle item must not open with a connective or pronoun: "a good, like parks or
# libraries" and "evenings, so book ahead and go" are two-part sentences, not lists of three.
_NOT_ITEM = (r"(?!(?:so|like|but|yet|which|who|whom|whose|that|including|with|without|such|because|while|"
             r"when|where|as|and|or|then|if|although|though|especially|from|for|to|in|on|at|by|i|we|you|he|"
             r"she|they|it|this|there)\b)")
# Matches start only at a token start ((?<![\w'-]), not \b): with \b a long hyphenated run made the
# search quadratic (5 s on 16k characters).
TRICOLON_RE = re.compile(
    r"(?<![\w'-])[\w'-]+(?: [\w'-]+){0,2}, " + _NOT_ITEM
    + r"[\w'-]+(?: [\w'-]+){0,2},? (?:and|or) [\w'-]+(?: [\w'-]+){0,2}\b", re.I)
# Repeated-opener triads the exclusion above would miss: "on time, on budget and on spec",
# "it improves focus, it reduces stress, and it builds confidence". All three items share the first word.
ANAPHORA_RE = re.compile(
    r"(?<![\w'-])(?P<w>[\w'-]+)(?: [\w'-]+){0,3}, (?P=w)\b(?: [\w'-]+){0,3},? (?:and|or) (?P=w)\b", re.I)
NOMINAL_RE = re.compile(r"\b[a-z]{4,}(?:tion|sion|ment|ness|ity|ance|ence)s?\b")
MD_BOLD_LEAD = re.compile(r"^\s*(?:[-*•]\s*)?\*\*[^*]{2,60}\*\*\s*[:—-]")
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")


def split_text(text: str) -> list[dict]:
    """Return sentence records: {text, para, bullet}."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    out: list[dict] = []
    para = 0
    for block in re.split(r"\n\s*\n", text):
        if not block.strip():
            continue
        lines = [ln for ln in block.split("\n") if ln.strip()]
        # bullets / headings are their own units; plain wrapped lines are joined
        groups: list[tuple[str, bool]] = []
        buf: list[str] = []
        for ln in lines:
            if _BULLET.match(ln) or MD_BOLD_LEAD.match(ln):
                if buf:
                    groups.append((" ".join(buf), False))
                    buf = []
                groups.append((ln.strip(), True))
            else:
                buf.append(ln.strip())
        if buf:
            groups.append((" ".join(buf), False))
        for chunk, is_bullet in groups:
            protected = _ABBR_RE.sub(lambda m: m.group(0).replace(".", "\u0000"), chunk)
            protected = re.sub(r"(\d)\.(\d)", "\\1\u0000\\2", protected)
            for s in _SENT_SPLIT.split(protected):
                s = s.replace("\u0000", ".").strip()
                if s:
                    out.append({"text": s, "para": para, "bullet": is_bullet})
        para += 1
    return out


def words_of(s: str) -> list[str]:
    return WORD_RE.findall(s)

# ---------------------------------------------------------------- features

def sentence_signals(s: str, lex: dict) -> dict:
    low = s.lower()
    ws = [w.lower().replace("’", "'") for w in words_of(s)]
    sig = {"strong": [], "moderate": [], "phrases": [], "emdash": 0, "transition": None,
           "participle": None, "tricolon": False, "vague": None, "contractions": 0,
           "first_person": 0, "question": s.rstrip().endswith(("?", "!")), "informal": 0,
           "digits": len(re.findall(r"\d+", s)), "paren": s.count("(") + s.count(";"),
           "markdown": bool(_BULLET.match(s) or MD_BOLD_LEAD.match(s)), "emoji": bool(EMOJI_RE.search(s)),
           "n_words": len(ws), "phrase_weight": 0.0, "tokens": ws, "nb": 0.0, "nb_top": []}
    seen = set()
    for w in ws:
        hit = lex["_words"].get(w)
        if hit and hit[1] not in seen:
            seen.add(hit[1])
            sig[hit[0]].append(hit[1])
    for tier, base, rx in lex["_multi"]:
        if rx.search(low) and base not in seen:
            seen.add(base)
            sig[tier].append(base)
    for label, weight, rx in lex["_phrases"]:
        if rx.search(s):
            sig["phrases"].append(label)
            sig["phrase_weight"] += weight
    sig["emdash"] = len(EMDASH_RE.findall(s))
    stripped = re.sub(r"^[\W_]+", "", low)
    for t in lex["_transitions"]:
        if stripped.startswith(t) and (len(stripped) == len(t) or not stripped[len(t)].isalpha()):
            sig["transition"] = t
            break
    m = lex["_participle"].search(s)
    if m:
        sig["participle"] = m.group(1).lower()
    else:
        m = ING_OPENER_RE.match(s.strip())
        if m and m.group(1).lower() not in NOT_PARTICIPLE:
            sig["participle"] = m.group(1).lower() + " (opener)"
    sig["tricolon"] = bool(TRICOLON_RE.search(s) or ANAPHORA_RE.search(s))
    m = lex["_vague"].search(s)
    if m:
        sig["vague"] = m.group(1).lower()
    sig["contractions"] = len(CONTRACTION_RE.findall(s))
    sig["first_person"] = sum(1 for w in ws if w in FIRST_PERSON)
    sig["informal"] = sum(1 for w in ws if w in lex["_informal"])
    sig["second_person"] = sum(1 for w in ws if w in SECOND_PERSON)
    sig["modals"] = sum(1 for w in ws if w in MODALS)
    sig["epistemic"] = len(EPISTEMIC_RE.findall(s))
    sig["passive"] = len(PASSIVE_RE.findall(s))
    raw = words_of(s)
    sig["names"] = sum(1 for w in raw[1:] if w[0].isupper() and w.lower() not in FIRST_PERSON)
    return sig


def _cv(xs: list[float]) -> float:
    if len(xs) < 2:
        return 0.0
    mu = sum(xs) / len(xs)
    if mu == 0:
        return 0.0
    var = sum((x - mu) ** 2 for x in xs) / (len(xs) - 1)
    return math.sqrt(var) / mu


def _mattr(tokens: list[str], window: int = 50) -> float:
    if not tokens:
        return 0.0
    if len(tokens) <= window:
        return len(set(tokens)) / len(tokens)
    vals = [len(set(tokens[i:i + window])) / window for i in range(0, len(tokens) - window + 1, 5)]
    return sum(vals) / len(vals)


def doc_features(sents: list[dict], sigs: list[dict], text: str) -> dict:
    tokens = [w.lower() for w in words_of(text)]
    n = max(len(tokens), 1)
    k = max(len(sents), 1)
    per100 = lambda c: 100.0 * c / n
    prose = [sg for sg, st in zip(sigs, sents) if not st["bullet"] and sg["n_words"] >= 3]
    lens = [sg["n_words"] for sg in prose] or [sg["n_words"] for sg in sigs] or [0]
    paras: dict[int, int] = {}
    for st, sg in zip(sents, sigs):
        paras[st["para"]] = paras.get(st["para"], 0) + sg["n_words"]
    return {
        "lex_strong": per100(sum(len(s["strong"]) for s in sigs)),
        "lex_moderate": per100(sum(len(s["moderate"]) for s in sigs)),
        "phrases": per100(sum(s["phrase_weight"] for s in sigs)),
        "emdash": per100(sum(s["emdash"] for s in sigs)),
        "transition": sum(1 for s in sigs if s["transition"]) / k,
        "participle": sum(1 for s in sigs if s["participle"]) / k,
        "tricolon": sum(1 for s in sigs if s["tricolon"]) / k,
        "vague": sum(1 for s in sigs if s["vague"]) / k,
        "sent_len_mean": sum(lens) / len(lens),
        "sent_len_cv": _cv(lens),
        "para_len_cv": _cv(list(paras.values())) if len(paras) >= 3 else None,
        "short_sent": sum(1 for x in lens if x <= 6) / len(lens),
        "long_sent": sum(1 for x in lens if x >= 35) / len(lens),
        "contractions": per100(sum(s["contractions"] for s in sigs)),
        "first_person": per100(sum(s["first_person"] for s in sigs)),
        "question": sum(1 for s in sigs if s["question"]) / k,
        "paren_semicolon": per100(sum(s["paren"] for s in sigs)),
        "informal": per100(sum(s["informal"] for s in sigs)),
        "digits": per100(sum(s["digits"] for s in sigs)),
        "mattr": _mattr(tokens),
        "word_len": sum(len(t) for t in tokens) / n,
        "nominal": per100(len(NOMINAL_RE.findall(text.lower()))),
        "markdown": sum(1 for s in sigs if s["markdown"] or s["emoji"]) / k,
        "second_person": per100(sum(s["second_person"] for s in sigs)),
        "modals": per100(sum(s["modals"] for s in sigs)),
        "epistemic": per100(sum(s["epistemic"] for s in sigs)),
        "passive": per100(sum(s["passive"] for s in sigs)),
        "names": per100(sum(s["names"] for s in sigs)),
    }

# ---------------------------------------------------------------- scoring

def _sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))


def score_doc(feats: dict, model: dict) -> tuple[float, list[tuple[str, float]]]:
    m = model["doc"]
    z = m["bias"]
    contrib = []
    for name, spec in m["features"].items():
        x = feats.get(name)
        if x is None:
            continue  # missing feature = population mean = 0 contribution
        x = min(max(x, spec.get("floor", x)), spec.get("cap", x))
        zx = (x - spec["mean"]) / (spec["std"] or 1.0)
        c = spec["w"] * zx
        z += c
        contrib.append((name, c))
    return _sigmoid(z * m.get("temperature", 1.0)), sorted(contrib, key=lambda t: -abs(t[1]))


def sentence_vector(sig: dict) -> dict:
    n = max(sig["n_words"], 1)
    return {
        "strong": len(sig["strong"]), "moderate": len(sig["moderate"]), "phrases": sig["phrase_weight"],
        "emdash": min(sig["emdash"], 2), "transition": 1.0 if sig["transition"] else 0.0,
        "participle": 1.0 if sig["participle"] else 0.0, "tricolon": 1.0 if sig["tricolon"] else 0.0,
        "vague": 1.0 if sig["vague"] else 0.0, "contractions": min(sig["contractions"], 2),
        "first_person": min(sig["first_person"], 2), "question": 1.0 if sig["question"] else 0.0,
        "informal": min(sig["informal"], 2), "digits": min(sig["digits"], 2),
        "paren": min(sig["paren"], 2), "markdown": 1.0 if (sig["markdown"] or sig["emoji"]) else 0.0,
        "len_short": 1.0 if n <= 6 else 0.0, "len_long": 1.0 if n >= 35 else 0.0,
        "len_mid": 1.0 if 14 <= n <= 30 else 0.0,
        "epistemic": min(sig["epistemic"], 2), "names": min(sig["names"], 3),
        "word_model": sig.get("nb", 0.0),
    }


def score_sentence(sig: dict, doc_logit: float, model: dict) -> float:
    m = model["sentence"]
    z = m["bias"] + m.get("doc_weight", 0.0) * doc_logit
    for k, v in sentence_vector(sig).items():
        z += m["weights"].get(k, 0.0) * v
    return _sigmoid(z)


def reasons_for(sig: dict) -> list[str]:
    r = []
    if sig["strong"]:
        r.append("AI-favoured words: " + ", ".join(sig["strong"]))
    if sig["moderate"]:
        r.append("overused words: " + ", ".join(sig["moderate"]))
    for p in sig["phrases"]:
        r.append("stock phrase: " + p)
    if sig["emdash"]:
        r.append(f"em dash x{sig['emdash']}")
    if sig["transition"]:
        r.append(f"signpost opener '{sig['transition']}'")
    if sig["participle"]:
        r.append(f"tacked-on ', {sig['participle']} ...' clause")
    if sig["tricolon"]:
        r.append("list of three")
    if sig["vague"]:
        r.append(f"vague attribution '{sig['vague']}'")
    if sig["markdown"] or sig["emoji"]:
        r.append("chatbot formatting (bold lead-in / heading / emoji)")
    if sig.get("nb_top"):
        r.append("AI-leaning word choice: " + ", ".join(sig["nb_top"]))
    return r


def has_ai_reason(sig: dict, model: dict) -> bool:
    """True if the sentence carries a named tell whose learned weight pushes toward AI.
    An em dash, for example, is named in the reasons but currently pushes toward human, so on its own it
    must not turn a sentence into a flag."""
    w = model.get("sentence", {}).get("weights", {})
    present = {
        "strong": sig["strong"], "moderate": sig["moderate"], "phrases": sig["phrases"],
        "emdash": sig["emdash"], "transition": sig["transition"], "participle": sig["participle"],
        "tricolon": sig["tricolon"], "vague": sig["vague"], "markdown": sig["markdown"] or sig["emoji"],
        "word_model": sig.get("nb_top"),
    }
    return any(v and w.get(k, 1.0) > 0 for k, v in present.items())


def apply_word_model(sigs: list[dict], feats: dict, vocab: dict) -> None:
    """Learned word log-odds (AI vs human), averaged per sentence and per document, shrunk toward 0 for short spans."""
    total, n = 0.0, 0
    for sg in sigs:
        vals = [(vocab[t], t) for t in sg["tokens"] if t in vocab]
        ssum = sum(v for v, _ in vals)
        sg["nb"] = ssum / (len(sg["tokens"]) + 4)
        shown = []
        if sg["nb"] > 0:  # name AI-leaning words only when the sentence's word choice leans AI overall
            for v, t in sorted(vals, reverse=True):
                if v >= 1.0 and t not in shown:
                    shown.append(t)
        sg["nb_top"] = shown[:4]
        total += ssum
        n += len(sg["tokens"])
    feats["word_model"] = total / (n + 10) if vocab else None

FEATURE_LABELS = {
    "lex_strong": "AI-favoured vocabulary", "lex_moderate": "overused formal vocabulary",
    "phrases": "stock AI phrases", "emdash": "em-dash rate", "transition": "signpost openers",
    "participle": "tacked-on participle clauses", "tricolon": "lists of three", "vague": "vague attribution",
    "sent_len_mean": "average sentence length", "sent_len_cv": "sentence-length variety (burstiness)",
    "para_len_cv": "paragraph-length variety", "short_sent": "very short sentences",
    "long_sent": "very long sentences", "contractions": "contractions", "first_person": "first-person voice",
    "question": "questions / exclamations", "paren_semicolon": "brackets and semicolons",
    "informal": "informal words", "digits": "specific numbers", "mattr": "vocabulary variety",
    "word_len": "average word length", "nominal": "nominalisations (-tion, -ment, -ity)",
    "markdown": "chatbot formatting", "second_person": "second-person 'you'", "modals": "modal verbs (may, would, could...)",
    "epistemic": "personal stance (I think, probably, maybe)", "passive": "agentless passives",
    "names": "named people, places and things", "word_model": "AI-leaning word choice (learned)",
}


ZERO_WIDTH = re.compile("[​-‍⁠﻿­]")
ODD_SPACE = re.compile("[  -    　]")
MIXED_SCRIPT = re.compile("[A-Za-z][Ͱ-ϿЀ-ӿ]|[Ͱ-ϿЀ-ӿ][A-Za-z]")


def tamper_check(text: str) -> tuple[str, list[str]]:
    """Find humanizer artefacts (hidden characters, look-alike letters, odd spaces); return cleaned text + notes."""
    notes = []
    zw, sp, mx = len(ZERO_WIDTH.findall(text)), len(ODD_SPACE.findall(text)), len(MIXED_SCRIPT.findall(text))
    if zw:
        notes.append(f"{zw} hidden zero-width/soft-hyphen characters")
    if sp:
        notes.append(f"{sp} non-standard spaces (thin/no-break)")
    if mx:
        notes.append(f"{mx} words mixing Latin with Cyrillic/Greek look-alike letters")
    clean = ODD_SPACE.sub(" ", ZERO_WIDTH.sub("", text))
    return clean, notes


def analyse(text: str, lex: dict, model: dict, threshold: float) -> dict:
    text, tamper = tamper_check(text)
    sents = split_text(text)
    sigs = [sentence_signals(s["text"], lex) for s in sents]
    feats = doc_features(sents, sigs, text)
    apply_word_model(sigs, feats, model.get("vocab", {}))
    p_doc, contrib = score_doc(feats, model)
    doc_logit = math.log(max(p_doc, 1e-6) / max(1 - p_doc, 1e-6))
    total_words = sum(sg["n_words"] for sg in sigs) or 1
    rows = []
    flagged_words = 0
    for i, (st, sg) in enumerate(zip(sents, sigs)):
        p = score_sentence(sg, doc_logit, model)
        reasons = reasons_for(sg)
        # Point only at sentences with a nameable tell: a sentence pushed over the line by the document
        # score alone gives the user nothing to fix.
        flag = p >= threshold and sg["n_words"] >= 4 and has_ai_reason(sg, model)
        if flag:
            flagged_words += sg["n_words"]
        rows.append({"i": i + 1, "text": st["text"], "p_ai": round(p, 3), "flag": flag, "reasons": reasons})
    n_words = len(words_of(text))
    ascii_letters = sum(1 for ch in text if ch.isascii() and ch.isalpha())
    letters = sum(1 for ch in text if ch.isalpha()) or 1
    warnings = []
    if n_words < MIN_WORDS:
        warnings.append(f"Only {n_words} words: under {MIN_WORDS}, scores are unreliable.")
    if ascii_letters / letters < 0.85:
        warnings.append("Text is mostly not English: the word lists and calibration are English-only.")
    if tamper:
        warnings.append("Humanizer artefacts found (" + "; ".join(tamper) + "). Detectors treat these as "
                        "evidence of tampering; remove them.")
    top = []
    for name, c in contrib[:6]:
        if abs(c) < 0.15:
            continue
        top.append({"feature": name, "label": FEATURE_LABELS.get(name, name),
                    "value": round(feats[name], 3) if feats.get(name) is not None else None,
                    "pushes": "AI" if c > 0 else "human", "weight": round(c, 2)})
    return {
        "words": n_words, "sentences": len(sents),
        "ai_likelihood": round(100 * p_doc), "ai_share": round(100 * flagged_words / total_words),
        "verdict": verdict(p_doc), "top_signals": top,
        "features": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in feats.items()},
        "sentence_rows": rows, "warnings": warnings, "tampering": tamper,
        "model": {k: v for k, v in model.get("meta", {}).items() if k in ("version", "documents", "metrics")},
    }


def verdict(p: float) -> str:
    if p >= 0.85:
        return "very likely AI-written"
    if p >= 0.65:
        return "likely AI-written or heavily AI-edited"
    if p >= 0.35:
        return "mixed or unclear"
    if p >= 0.15:
        return "likely human-written"
    return "very likely human-written"

# ---------------------------------------------------------------- facts guard

STOP_CAPS = {"The", "A", "An", "I", "It", "This", "That", "These", "Those", "In", "On", "At", "For", "But",
             "And", "Or", "So", "If", "When", "While", "As", "We", "They", "He", "She", "You", "My", "Our",
             "Their", "His", "Her", "Its", "Your", "There", "Here", "What", "Why", "How", "Who", "Where", "Which",
             "However", "Moreover", "Furthermore", "Additionally", "Overall", "Finally", "First", "Second",
             "Also", "Yet", "Still", "Then", "Now", "One", "Some", "Many", "Most", "Each", "Every", "Not",
             "No", "Yes", "Of", "To", "By", "With", "From", "After", "Before", "Because", "Although", "Though"}


def extract_facts(text: str) -> dict:
    t = text.replace("’", "'").replace("“", '"').replace("”", '"')
    numbers = sorted(set(m.strip(".,") for m in re.findall(r"(?<![\w.])\d[\d,.]*%?", t)))
    quotes = sorted(set(re.findall(r'"([^"\n]{4,200})"', t)))
    cites = sorted(set(re.findall(r"\([A-Z][A-Za-z'-]+(?: et al\.)?(?:,? (?:and|&) [A-Z][A-Za-z'-]+)?,? \d{4}[a-z]?(?:, p+\. ?\d+)?\)", t)
                       + re.findall(r"\[\d+(?:[,–-]\s?\d+)*\]", t)))
    links = sorted(set(re.findall(r"https?://\S+", t)))
    names = set()
    for m in re.finditer(r"(?<![.!?:]\s)(?<!^)\b([A-Z][a-z]+[A-Za-z]*(?:[ -][A-Z][a-z]+[A-Za-z]*)*|[A-Z]{2,}[a-z]?)\b", t, re.M):
        cand = m.group(1)
        if cand.split()[0] not in STOP_CAPS and len(cand) > 1:
            names.add(cand)
    return {"numbers": numbers, "names": sorted(names), "quotes": quotes, "citations": cites, "links": links}


def compare(old: str, new: str, lex: dict, model: dict, threshold: float) -> dict:
    a, b = analyse(old, lex, model, threshold), analyse(new, lex, model, threshold)
    fa, fb = extract_facts(old), extract_facts(new)
    new_low = new.lower().replace("’", "'")
    missing = {}
    for key in ("numbers", "quotes", "citations", "links"):
        gone = [x for x in fa[key] if x not in fb[key] and x.lower() not in new_low]
        if gone:
            missing[key] = gone
    gone_names = [x for x in fa["names"] if x.lower() not in new_low]
    if gone_names:
        missing["names"] = gone_names
    added_numbers = [x for x in fb["numbers"] if x not in fa["numbers"]]
    return {"before": a, "after": b, "length_ratio": round(b["words"] / max(a["words"], 1), 2),
            "missing_facts": missing, "added_numbers": added_numbers}

# ---------------------------------------------------------------- model views (optional, --deep)

def deep_views(text: str) -> tuple[dict | None, str]:
    """Run deep_check.mjs on this text's own sentences; return its JSON or (None, why it could not run)."""
    node = shutil.which("node")
    if not node:
        return None, "Node.js not found"
    job = {"text": text, "sentences": [{"text": s["text"], "bullet": s["bullet"]} for s in split_text(text)]}
    fd, tmp = tempfile.mkstemp(suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(job, fh, ensure_ascii=False)
        out = subprocess.run([node, str(HERE / "deep_check.mjs"), "--job", tmp, "--json"], capture_output=True,
                             text=True, encoding="utf-8", errors="replace", timeout=900)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, f"deep_check failed ({e.__class__.__name__})"
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass
    if out.returncode == 2:
        return None, ("models not set up (one-time, about 500 MB of packages plus ~400 MB of models, needs the "
                      "user's yes): npm install --prefix ~/.cache/humanizer @huggingface/transformers@3")
    if out.returncode != 0:
        # deep_check prints its own error last; earlier lines may be onnxruntime warnings
        lines = [ln.strip() for ln in out.stderr.splitlines() if ln.strip()]
        return None, (lines[-1][:200] if lines else "deep_check failed")
    try:
        d = json.loads(out.stdout)
        float(d["tmr"]["p_ai"])
        return d, ""
    except (ValueError, KeyError, TypeError):
        return None, "deep_check printed no score"


METHOD_NAMES = {"pattern": "the pattern scorer", "classifier": "the trained classifier",
                "predictability": "the predictability check"}
METHOD_HINTS = {
    "classifier": "it also flags about a third of casual human writing (forum posts, how-tos, student essays)",
    "pattern": "it over-flags formal academic writing, but also catches modern AI text the others miss",
    "predictability": "it over-flags plain explanatory writing (how-to guides, student essays, encyclopedic "
                      "and academic prose)",
}


def combine(scores: dict[str, float]) -> tuple[int, str, int]:
    """Mean of the method scores, and a verdict from how many say AI (>= 50%). The methods fail on different
    genres, so agreement is the strong signal. With all three, 1 vote was far more often a human text than
    an AI one, so it reads 'leans human'; with two (predictability not run) it stays 'unclear'
    (evals/README.md §7)."""
    pct = round(100 * sum(scores.values()) / len(scores))
    ai = [k for k, v in scores.items() if v >= .5]
    n = len(scores)
    if len(ai) == n:
        return pct, f"likely AI-written: all {n} methods agree", len(ai)
    if not ai:
        return pct, f"likely human-written: all {n} methods agree", 0
    if len(ai) == 1:
        lead = "leans human" if n >= 3 else "unclear"
        return pct, f"{lead}: only {METHOD_NAMES[ai[0]]} says AI; {METHOD_HINTS[ai[0]]}", 1
    human = [k for k in scores if k not in ai]
    return pct, f"leans AI: {len(ai)} of {n} methods say AI ({METHOD_NAMES[human[0]]} says human)", len(ai)


def add_deep(res: dict, text: str) -> None:
    d, err = deep_views(tamper_check(text)[0])
    res["deep_error"], res["model_score"] = err, None
    if d is None:
        return
    rows = res["sentence_rows"]
    res["model_score"] = round(100 * d["tmr"]["p_ai"])
    scores = {"pattern": res["ai_likelihood"] / 100, "classifier": d["tmr"]["p_ai"]}
    pr = d.get("predictable") or {}
    if isinstance(pr.get("p_ai"), (int, float)):
        scores["predictability"] = pr["p_ai"]
        res["predictable"] = {"score": round(100 * pr["p_ai"]), "perplexity": round(pr["perplexity"], 1),
                              "burstiness": round(pr["burstiness"], 2), "model": pr["model"],
                              "highlighted": round(100 * pr["predictable_share"])}
        for s in pr["sentences"]:
            if s.get("flag") and s["i"] < len(rows):
                rows[s["i"]]["predictable"] = True
    elif pr:
        res["predictable"] = {"error": pr.get("error") or "no score"}
    w = d.get("windows")
    if w:
        res["windows"] = {"pct": w["pct"], "shown": w["shown"], "prose_words": w["qualifying_words"],
                          "min_words": w["min_words"]}
        for s in w.get("sentences", []):
            if s["p"] >= .5 and s["i"] < len(rows):
                rows[s["i"]]["window_ai"] = True
    res["combined"], res["combined_verdict"], res["votes"] = combine(scores)
    res["methods"] = len(scores)


def _windows_text(w: dict) -> str:
    if w["pct"] is None:
        return f"no score ({w['prose_words']} words of prose; Turnitin needs {w['min_words']})"
    if w["shown"] == "*":
        return f"* ({w['pct']}% of {w['prose_words']} prose words; Turnitin shows 1-19% as an asterisk)"
    return f"{w['shown']} of {w['prose_words']} prose words"


def _deep_lines(res: dict) -> list[str]:
    if "deep_error" not in res:
        return []
    if res["model_score"] is None:
        return [f"Model views: not run ({res['deep_error']}). Pattern score only."]
    out = ["\nDetector views (each rebuilds one family of checkers; none is the real product):",
           f"  Pattern scorer (style tells)                    {res['ai_likelihood']:>3}%",
           f"  Trained classifier (GPTZero/Originality type)   {res['model_score']:>3}%"]
    pr = res.get("predictable")
    if pr and "score" in pr:
        out.append(f"  Predictability (ZeroGPT type)                   {pr['score']:>3}%   perplexity {pr['perplexity']}, "
                   f"burstiness {pr['burstiness']}, {pr['highlighted']}% of the text in highlighted sentences")
    elif pr:
        out.append(f"  Predictability: not run ({pr['error']})")
    if res.get("windows"):
        out.append(f"  Turnitin-style windows                          {_windows_text(res['windows'])}")
    out.append(f"Combined: {res['combined']}%  ({res['combined_verdict']})")
    return out


def _view_tags(r: dict) -> str:
    tags = [t for k, t in (("window_ai", "Turnitin-style"), ("predictable", "predictable")) if r.get(k)]
    return f"  [also: {', '.join(tags)}]" if tags else ""


# ---------------------------------------------------------------- output

def _short(s: str, n: int = 150) -> str:
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1] + "…"


def render(res: dict, top_n: int) -> str:
    out = [f"AI likelihood: {res['ai_likelihood']}%  ({res['verdict']})",
           f"AI-like share of text: {res['ai_share']}%  "
           f"({sum(1 for r in res['sentence_rows'] if r['flag'])} of {res['sentences']} sentences flagged, {res['words']} words)"]
    out += _deep_lines(res)
    for w in res["warnings"]:
        out.append("WARNING: " + w)
    if res["top_signals"]:
        out.append("\nStrongest signals:")
        for t in res["top_signals"]:
            out.append(f"  - {t['label']} = {t['value']}  -> pushes {t['pushes']} ({t['weight']:+})")
    flagged = sorted((r for r in res["sentence_rows"] if r["flag"]), key=lambda r: -r["p_ai"])[:top_n]
    if flagged:
        out.append("\nFlagged sentences (most AI-like first):")
        for r in flagged:
            why = "; ".join(r["reasons"])
            out.append(f"  [{r['i']}] {round(100 * r['p_ai'])}%  {_short(r['text'])}\n        why: {why}{_view_tags(r)}")
    out += _view_only_lines(res["sentence_rows"], top_n)
    return "\n".join(out)


def _view_only_lines(rows: list[dict], top_n: int) -> list[str]:
    """Sentences that the model views highlight but the pattern scorer does not flag."""
    extra = [r for r in rows if not r["flag"] and (r.get("window_ai") or r.get("predictable"))]
    if not extra:
        return []
    extra.sort(key=lambda r: -(bool(r.get("window_ai")) + bool(r.get("predictable"))))
    out = ["\nAlso highlighted by the model views (no named tell, so judge by ear):"]
    for r in extra[: min(top_n, 6)]:
        out.append(f"  [{r['i']}] {_short(r['text'], 110)}{_view_tags(r)}")
    return out


def render_compare(c: dict, top_n: int) -> str:
    a, b = c["before"], c["after"]
    out = ["            before   after",
           f"AI likely   {a['ai_likelihood']:>5}%  {b['ai_likelihood']:>5}%",
           f"AI share    {a['ai_share']:>5}%  {b['ai_share']:>5}%",
           f"flagged     {sum(r['flag'] for r in a['sentence_rows']):>6}  {sum(r['flag'] for r in b['sentence_rows']):>6}",
           f"words       {a['words']:>6}  {b['words']:>6}   (length ratio {c['length_ratio']})"]
    if a.get("model_score") is not None and b.get("model_score") is not None:
        out.append(f"classifier  {a['model_score']:>5}%  {b['model_score']:>5}%   (trained classifier, TMR)")
        pa, pb = a.get("predictable", {}), b.get("predictable", {})
        if "score" in pa and "score" in pb:
            out.append(f"predictable {pa['score']:>5}%  {pb['score']:>5}%   (perplexity {pa['perplexity']} -> {pb['perplexity']}, "
                       f"burstiness {pa['burstiness']} -> {pb['burstiness']})")
        else:
            why = pa.get("error") or pb.get("error") or "no score"
            out.append(f"predictable: not run ({why}); the verdicts below use "
                       f"{a.get('methods', 2)} and {b.get('methods', 2)} methods")
        if a.get("windows") and b.get("windows"):
            fmt = lambda w: "n/a" if w["pct"] is None else w["shown"]
            out.append(f"Turnitin-st {fmt(a['windows']):>6}  {fmt(b['windows']):>6}   (share of prose; * = 1-19%)")
        out.append(f"combined    {a['combined']:>5}%  {b['combined']:>5}%   after: {b['combined_verdict']}")
    elif "deep_error" in b:
        out.append(f"model views: not run ({b['deep_error'] or a['deep_error']})")
    if c["missing_facts"]:
        out.append("\nMISSING FROM REWRITE (restore these):")
        for k, v in c["missing_facts"].items():
            out.append(f"  {k}: " + " | ".join(v[:15]))
    else:
        out.append("\nFacts check: all numbers, names, quotes, citations and links kept.")
    if c["added_numbers"]:
        out.append("NEW NUMBERS IN REWRITE (verify they are not invented): " + ", ".join(c["added_numbers"]))
    flagged = sorted((r for r in b["sentence_rows"] if r["flag"]), key=lambda r: -r["p_ai"])[:top_n]
    if flagged:
        out.append("\nStill flagged in the rewrite:")
        for r in flagged:
            out.append(f"  [{r['i']}] {round(100 * r['p_ai'])}%  {_short(r['text'])}\n        why: {'; '.join(r['reasons'])}{_view_tags(r)}")
    out += _view_only_lines(b["sentence_rows"], top_n)
    return "\n".join(out)


def read_input(path: str) -> str:
    if path == "-":
        data = sys.stdin.buffer.read()
        return data.decode("utf-8-sig", errors="replace")
    return Path(path).read_text(encoding="utf-8-sig", errors="replace")


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Score text for AI-writing tells.")
    ap.add_argument("file", nargs="?", help="text file, or - for stdin")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--facts", action="store_true")
    ap.add_argument("--compare", nargs=2, metavar=("OLD", "NEW"))
    ap.add_argument("--threshold", type=float, default=0.5)
    ap.add_argument("--top", type=int, default=12)
    ap.add_argument("--deep", action="store_true", help="also run the model views (deep_check.mjs)")
    args = ap.parse_args(argv)
    lex, model = load_lexicon(), load_model()
    if args.compare:
        old, new = read_input(args.compare[0]), read_input(args.compare[1])
        c = compare(old, new, lex, model, args.threshold)
        if args.deep:
            add_deep(c["before"], old)
            add_deep(c["after"], new)
        print(json.dumps(c, ensure_ascii=False, indent=1) if args.json else render_compare(c, args.top))
        return 0
    if not args.file:
        ap.error("give a FILE, - for stdin, or --compare OLD NEW")
    text = read_input(args.file)
    if not text.strip():
        print("Empty input.")
        return 1
    if args.facts:
        print(json.dumps(extract_facts(text), ensure_ascii=False, indent=1))
        return 0
    res = analyse(text, lex, model, args.threshold)
    if args.deep:
        add_deep(res, text)
    print(json.dumps(res, ensure_ascii=False, indent=1) if args.json else render(res, args.top))
    return 0


if __name__ == "__main__":
    sys.exit(main())
