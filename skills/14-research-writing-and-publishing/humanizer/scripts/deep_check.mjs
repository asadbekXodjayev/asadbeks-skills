#!/usr/bin/env node
// deep_check: the model-based detector views of the humanizer skill, run locally with transformers.js.
//   tmr          a trained classifier (TMR, RoBERTa-base, MIT; top of the RAID leaderboard). The family of
//                GPTZero 5, Pangram, Originality and Copyleaks: a transformer fine-tuned on human vs AI text.
//   predictable  how predictable each word is to a small language model: perplexity, burstiness and the
//                Fast-DetectGPT curvature score. The family of ZeroGPT and the original GPTZero.
//   windows      Turnitin's published method rebuilt on TMR: overlapping windows of 5-10 prose sentences,
//                each sentence scored in context, % = share of prose words in AI sentences, 300-word minimum,
//                1-19% shown as "*". Same method, not Turnitin's model.
// Calibration of the predictability score: lm_model.json (fitted by evals/fit_lm.py; numbers in evals/README.md).
//
// One-time setup (about 500 MB of packages, kept OUT of the skill folder):
//   npm install --prefix ~/.cache/humanizer @huggingface/transformers@3
// (set HUMANIZER_HOME to use another folder). Models download on first run into the same folder:
// TMR 124 MB + the language model named in lm_model.json.
//
// Usage:
//   node deep_check.mjs FILE [--json]           all views for a text file
//   node deep_check.mjs --job JOB.json --json   used by ai_check.py --deep: {"text", "sentences":[{"text","bullet"}]}
//   --only tmr                                  skip the language model and the windows (fast)
import { createRequire } from "node:module";
import { existsSync, readFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const HOME = process.env.HUMANIZER_HOME || join(homedir(), ".cache", "humanizer");
const TMR = "onnx-community/tmr-ai-text-detector-ONNX";
const LMCFG = JSON.parse(readFileSync(join(HERE, "lm_model.json"), "utf8"));

let T;
try {
  T = createRequire(join(HOME, "noop.js"))("@huggingface/transformers");
} catch {
  console.error(`deep_check: dependencies not installed. One-time setup (~500 MB, models download on first run):\n` +
    `  npm install --prefix "${HOME}" @huggingface/transformers@3`);
  process.exit(2);
}
T.env.cacheDir = join(HOME, "models");
T.env.allowLocalModels = false;
const fail = (e) => { console.error(`deep_check: ${String(e?.message || e).split("\n")[0].slice(0, 300)}`); process.exit(1); };
process.on("unhandledRejection", fail);
process.on("uncaughtException", fail);

const args = process.argv.slice(2);
const usage = () => {
  console.error("usage: node deep_check.mjs FILE [--json] [--only tmr] | --job JOB.json --json | " +
    "--calibrate IN OUT [--lm repo#file] [--observer repo#file|none] | --batch IN OUT");
  process.exit(1);
};
const valueOf = (flag, n = 1) => {
  const k = args.indexOf(flag);
  if (k < 0) return null;
  const v = args.slice(k + 1, k + 1 + n);
  if (v.length < n || v.some((x) => x.startsWith("--"))) usage();
  return n === 1 ? v[0] : v;
};
const asJson = args.includes("--json");
const only = valueOf("--only") ?? "";
if (only && only !== "tmr") usage();
const jobPath = valueOf("--job");
const file = args.find((a, i) => !a.startsWith("--") && !["--job", "--only"].includes(args[i - 1]));
const words = (s) => (s.match(/\S+/g) || []).length;
const letterWords = (s) => (s.match(/[A-Za-z]+(?:['’][A-Za-z]+)*/g) || []).length; // = ai_check.py WORD_RE
const softmax = (a) => {
  const m = Math.max(...a);
  const e = a.map((x) => Math.exp(x - m));
  const s = e.reduce((p, c) => p + c, 0);
  return e.map((x) => x / s);
};

// ------------------------------------------------------------------ input
function splitSentences(text) {
  // Approximate splitter for direct FILE use (ai_check.py --deep sends its own sentences via --job, so
  // results there are exact). Wrapped lines are joined; bullets and headings stay separate units.
  const out = [];
  const isBullet = (l) => /^\s*(?:[-*•▪◦–]|\d{1,2}[.)]|#{1,6})\s+|^\s*(?:[-*•]\s*)?\*\*[^*]{2,60}\*\*\s*[:—-]/.test(l);
  const push = (chunk, bullet) => {
    for (const s of chunk.split(/(?<=[.!?…]["'”’)\]]*)\s+(?=["'“‘(\[]?[A-Z0-9])/)) if (s.trim()) out.push({ text: s.trim(), bullet });
  };
  for (const para of text.replace(/\r\n?/g, "\n").split(/\n\s*\n/)) {
    let buf = [];
    for (const line of para.split("\n").filter((l) => l.trim())) {
      if (isBullet(line)) {
        if (buf.length) { push(buf.join(" "), false); buf = []; }
        push(line.trim(), true);
      } else buf.push(line.trim());
    }
    if (buf.length) push(buf.join(" "), false);
  }
  return out;
}
let sents = [];
function loadJob() {
  let job;
  if (jobPath) job = JSON.parse(readFileSync(jobPath, "utf8"));
  else {
    if (!file || (!existsSync(file) && file !== "-")) { console.error("usage: node deep_check.mjs FILE [--json] | --job JOB.json"); process.exit(1); }
    const text = readFileSync(file === "-" ? 0 : file, "utf8").replace(/^﻿/, "");
    job = { text, sentences: splitSentences(text) };
  }
  sents = job.sentences.map((s) => ({ ...s, text: s.text.replace(/\s+/g, " ").trim() }));
  return job.text ?? sents.map((s) => s.text).join(" ");
}

// ------------------------------------------------------------------ TMR classifier
let tmrTok, tmrModel;
async function tmrScore(s) {
  if (!tmrModel) {
    tmrTok = await T.AutoTokenizer.from_pretrained(TMR);
    tmrModel = await T.AutoModelForSequenceClassification.from_pretrained(TMR, { dtype: "q8" });
  }
  // TMR reads paragraph breaks as an AI signal (the same words scored 98% with "\n\n" and 1% without),
  // so every input is collapsed to single spaces.
  const inputs = await tmrTok(s.replace(/\s+/g, " ").trim(), { truncation: true, max_length: 512 });
  const { logits } = await tmrModel(inputs);
  return softmax(Array.from(logits.data))[1];
}
// Document score: chunks of whole paragraphs, about 120-380 words each (RoBERTa reads at most 512 tokens).
function chunks(text) {
  const paras = text.replace(/\r\n?/g, "\n").split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean);
  const out = [];
  let cur = [], n = 0;
  for (const p of paras) {
    const w = words(p);
    if (w > 380) {
      if (cur.length) { out.push(cur.join(" ")); cur = []; n = 0; }
      const ws = p.split(/\s+/);
      for (let i = 0; i < ws.length; i += 350) {
        out.push(ws.slice(i, i + 380).join(" "));
        if (i + 380 >= ws.length) break; // the next slice would sit inside this one
      }
      continue;
    }
    if (n + w > 380 && n >= 120) { out.push(cur.join(" ")); cur = []; n = 0; }
    cur.push(p);
    n += w;
  }
  if (cur.length) out.push(cur.join(" "));
  return out;
}
async function tmrDoc(text) {
  const parts = [];
  for (const c of chunks(text)) parts.push({ words: words(c), p_ai: await tmrScore(c), start: c.slice(0, 70) });
  const den = parts.reduce((a, b) => a + b.words, 0) || 1;
  return { p_ai: parts.reduce((a, b) => a + b.p_ai * b.words, 0) / den, chunks: parts };
}

// ------------------------------------------------------------------ Turnitin-style windows
// Only prose counts: sentences that are not bullets, list items or headings. Windows of 5-10 sentences
// (at least ~150 words), a new window every 2 sentences; each sentence takes the mean score of the
// windows that contain it. % = share of prose words in sentences scoring 0.5 or more.
const MIN_PROSE_WORDS = 300;
async function windowsView() {
  const prose = sents.map((s, i) => ({ ...s, i, w: letterWords(s.text) }))
    .filter((s) => !s.bullet && s.w >= 4 && /[.!?…]["'”’)\]]*$/.test(s.text));
  const qWords = prose.reduce((a, b) => a + b.w, 0);
  if (qWords < MIN_PROSE_WORDS) return { qualifying_words: qWords, min_words: MIN_PROSE_WORDS, pct: null, shown: "n/a" };
  const acc = prose.map(() => []);
  let nWin = 0;
  for (let st = 0; st < prose.length; st += 2) {
    let end = st, w = 0;
    while (end < prose.length && (end - st < 5 || w < 150) && end - st < 10) w += prose[end++].w;
    // A short tail (fewer than 5 sentences left) is scored as the last 5 sentences, so every sentence
    // gets at least one window; the loop then ends because the tail reached the last sentence.
    const s0 = end - st < 5 ? Math.max(0, end - 5) : st;
    const p = await tmrScore(prose.slice(s0, end).map((s) => s.text).join(" "));
    nWin++;
    for (let k = s0; k < end; k++) acc[k].push(p);
    if (end >= prose.length) break;
  }
  const rows = prose.map((s, k) => ({ i: s.i, p: acc[k].reduce((a, b) => a + b, 0) / (acc[k].length || 1) }));
  const aiWords = rows.reduce((a, r, k) => a + (r.p >= 0.5 ? prose[k].w : 0), 0);
  const pct = Math.round((100 * aiWords) / qWords);
  return { qualifying_words: qWords, min_words: MIN_PROSE_WORDS, windows: nWin, pct,
           shown: pct === 0 ? "0%" : pct < 20 ? "*" : `${pct}%`, sentences: rows };
}

// ------------------------------------------------------------------ predictability (small LM)
const BLOCK = 512;
async function loadLM(spec) {
  return T.AutoModelForCausalLM.from_pretrained(spec.repo, spec.file ? { dtype: "q8", model_file_name: spec.file } : { dtype: "q8" });
}
function logSoftmaxStats(d, off, V, target) {
  let m = -Infinity;
  for (let v = 0; v < V; v++) if (d[off + v] > m) m = d[off + v];
  let z = 0;
  for (let v = 0; v < V; v++) z += Math.exp(d[off + v] - m);
  const lz = m + Math.log(z);
  let H = 0, V2 = 0, rank = 1;
  const actual = d[off + target];
  for (let v = 0; v < V; v++) {
    const lp = d[off + v] - lz, p = Math.exp(lp);
    H -= p * lp;
    V2 += p * lp * lp;
    if (d[off + v] > actual) rank++;
  }
  return { lp: actual - lz, H, va: V2 - H * H, rank, lz };
}
let LM = null;
async function predictableFeatures(ss) {
  if (!LM) {
    LM = { tok: await T.AutoTokenizer.from_pretrained(LMCFG.repo), lm: await loadLM(LMCFG),
           obs: LMCFG.observer ? await loadLM(LMCFG.observer) : null };
    LM.bos = LM.tok.model?.tokens_to_ids?.get?.("<|endoftext|>") ?? 0;
  }
  const { tok, lm, obs, bos } = LM;
  const ids = [], sentOf = [];
  ss.forEach((s, j) => {
    for (const x of tok.encode((j ? " " : "") + s.text, { add_special_tokens: false })) { ids.push(x); sentOf.push(j); }
  });
  if (ids.length < 20) return null;
  const run = async (model, blk) => {
    const n = blk.length + 1;
    const input_ids = new T.Tensor("int64", BigInt64Array.from([bos, ...blk].map(BigInt)), [1, n]);
    const attention_mask = new T.Tensor("int64", new BigInt64Array(n).fill(1n), [1, n]);
    return (await model({ input_ids, attention_mask })).logits;
  };
  const st = [];
  for (let s0 = 0; s0 < ids.length; s0 += BLOCK) {
    const blk = ids.slice(s0, s0 + BLOCK);
    const L = await run(lm, blk);
    const Lo = obs ? await run(obs, blk) : null;
    const V = L.dims[2];
    if (L.dims[1] !== blk.length + 1 || (Lo && (Lo.dims[2] !== V || Lo.dims[1] !== L.dims[1])))
      throw new Error("language model output has an unexpected shape (the observer must share the tokenizer)");
    for (let i = 0; i < blk.length; i++) {
      const off = i * V;
      const a = logSoftmaxStats(L.data, off, V, blk[i]);
      if (Lo) {
        // Binoculars cross-perplexity: observer probabilities against the performer's log-probabilities.
        const o = Lo.data;
        let mo = -Infinity;
        for (let v = 0; v < V; v++) if (o[off + v] > mo) mo = o[off + v];
        let zo = 0;
        for (let v = 0; v < V; v++) zo += Math.exp(o[off + v] - mo);
        const lzo = mo + Math.log(zo);
        let x = 0;
        for (let v = 0; v < V; v++) x -= Math.exp(o[off + v] - lzo) * (L.data[off + v] - a.lz);
        a.xent = x;
      }
      st.push(a);
    }
  }
  const n = st.length;
  const sum = (f, xs = st) => xs.reduce((acc, x) => acc + f(x), 0);
  const lpSum = sum((x) => x.lp), HSum = sum((x) => x.H), vaSum = sum((x) => x.va);
  const perSent = [];
  ss.forEach((s, j) => {
    const t = st.filter((_, i) => sentOf[i] === j);
    if (t.length < 8) return;
    const lp = sum((x) => x.lp, t), H = sum((x) => x.H, t), va = sum((x) => x.va, t);
    // Higher = more AI-like. With an observer: minus the sentence's Binoculars ratio, the same signal as the
    // document score; without one: the Fast-DetectGPT curvature of the sentence.
    const score = obs ? lp / sum((x) => x.xent, t) : (lp + H) / Math.sqrt(va || 1);
    perSent.push({ i: j, n: t.length, w: words(s.text), ppl: Math.exp(-lp / t.length), score });
  });
  const lpp = perSent.map((s) => Math.log(s.ppl));
  const mean = lpp.reduce((a, b) => a + b, 0) / (lpp.length || 1);
  const f = {
    loglik: lpSum / n,
    logrank: sum((x) => Math.log(x.rank)) / n,
    entropy: HSum / n,
    fdg: (lpSum + HSum) / Math.sqrt(vaSum || 1),
    burst_sd: Math.sqrt(lpp.reduce((a, b) => a + (b - mean) ** 2, 0) / (lpp.length || 1)),
    top10: st.filter((x) => x.rank <= 10).length / n,
  };
  if (obs) f.bino = (-lpSum / n) / (sum((x) => x.xent) / n);
  return { f, n, perplexity: Math.exp(-lpSum / n), perSent };
}

async function predictableView() {
  const r = await predictableFeatures(sents);
  if (!r) return { error: "too short" };
  const missing = LMCFG.feats.filter((k) => !Number.isFinite(r.f[k]));
  if (missing.length) return { error: `lm_model.json needs ${missing.join(", ")}, which this model setup does not produce; re-run evals/fit_lm.py` };
  let z = LMCFG.b;
  LMCFG.feats.forEach((k, idx) => { z += LMCFG.w[idx] * (r.f[k] - LMCFG.mu[k]) / LMCFG.sd[k]; });
  if (!Number.isFinite(z)) return { error: "predictability score is not a number" };
  let hiWords = 0, allWords = 0;
  for (const s of r.perSent) {
    // Strictly above: the threshold is the score at which human sentences reach 90% of their words.
    s.flag = s.score > LMCFG.sentence_threshold;
    allWords += s.w;
    if (s.flag) hiWords += s.w;
  }
  return { model: LMCFG.name, tokens: r.n, p_ai: 1 / (1 + Math.exp(-z)), perplexity: r.perplexity,
           burstiness: r.f.burst_sd, curvature: r.f.fdg, binoculars: r.f.bino ?? null,
           predictable_share: allWords ? hiWords / allWords : 0, features: r.f, sentences: r.perSent };
}

// ------------------------------------------------------------------ run
if (args.includes("--calibrate")) {
  // Feature dump for evals/fit_lm.py: --calibrate IN.jsonl OUT.jsonl [--lm repo#file] [--observer repo#file|none].
  // IN lines: {"sentences": [text, ...], ...any other fields}, copied through to OUT with the features.
  // --lm alone means one model with no observer (sentence scores are then curvature); add --observer for a pair.
  const [inP, outP] = valueOf("--calibrate", 2);
  const spec = (v) => { const [repo, f] = v.split("#"); return { repo, file: f }; };
  if (args.includes("--lm")) Object.assign(LMCFG, spec(valueOf("--lm")), { observer: null });
  if (args.includes("--observer")) {
    const v = valueOf("--observer");
    LMCFG.observer = v === "none" ? null : spec(v);
  }
  // Every record names the models it was scored with, so fit_lm.py --write cannot mix setups.
  const lmId = { repo: LMCFG.repo, file: LMCFG.file ?? null, observer: LMCFG.observer ?? null,
                 sentence_score: LMCFG.observer ? "neg_binoculars" : "curvature" };
  const { writeFileSync, appendFileSync } = await import("node:fs");
  const lines = readFileSync(inP, "utf8").split(/\r?\n/).filter(Boolean);
  writeFileSync(outP, "");
  for (const [k, line] of lines.entries()) {
    try {
      const rec = JSON.parse(line);
      const ss = rec.sentences.map((x) => ({ text: (typeof x === "string" ? x : x.text).replace(/\s+/g, " ").trim() }));
      delete rec.sentences;
      const r = await predictableFeatures(ss);
      appendFileSync(outP, JSON.stringify({ ...rec, ...(r ? r.f : {}), n_tok: r ? r.n : 0, lm: lmId,
        sent: r ? r.perSent.map((x) => [x.w, +x.score.toFixed(3)]) : [] }) + "\n");
    } catch (e) {
      console.error(`record ${k} skipped: ${String(e.message || e).slice(0, 150)}`);
    }
    if (k % 50 === 0) console.error(`${k}/${lines.length}`);
  }
  process.exit(0);
}
async function allViews(text) {
  const res = { words: words(text), tmr: await tmrDoc(text) };
  if (only !== "tmr") {
    res.windows = await windowsView();
    try {
      res.predictable = await predictableView();
    } catch (e) {
      res.predictable = { error: String(e.message || e).slice(0, 200) };
    }
  }
  return res;
}
if (args.includes("--batch")) {
  // Evaluation: --batch IN.jsonl OUT.jsonl, IN lines {"text", "sentences":[{"text","bullet"}], ...};
  // OUT lines keep the other fields and add "views" (the same JSON as --job, minus per-sentence detail).
  const [inP, outP] = valueOf("--batch", 2);
  const { writeFileSync, appendFileSync } = await import("node:fs");
  const lines = readFileSync(inP, "utf8").split(/\r?\n/).filter(Boolean);
  writeFileSync(outP, "");
  for (const [k, line] of lines.entries()) {
    try {
      const rec = JSON.parse(line);
      sents = rec.sentences.map((s) => ({ ...s, text: s.text.replace(/\s+/g, " ").trim() }));
      const v = await allViews(rec.text);
      delete rec.sentences;
      delete rec.text;
      if (v.predictable?.sentences) v.predictable.sentences = v.predictable.sentences.map((x) => [x.w, +x.score.toFixed(3)]);
      if (v.windows?.sentences) delete v.windows.sentences;
      appendFileSync(outP, JSON.stringify({ ...rec, views: v }) + "\n");
    } catch (e) {
      console.error(`record ${k} skipped: ${String(e.message || e).slice(0, 150)}`);
    }
    if (k % 50 === 0) console.error(`${k}/${lines.length}`);
  }
  process.exit(0);
}
const res = await allViews(loadJob());
const pct = (x) => `${Math.round(100 * x)}%`;
if (asJson) console.log(JSON.stringify(res));
else {
  console.log(`Trained classifier (TMR):      ${pct(res.tmr.p_ai)} AI  (${res.words} words${res.words < 100 ? ", too short to trust" : ""})`);
  if (res.predictable) {
    const p = res.predictable;
    console.log(p.error ? `Predictability: not run (${p.error})`
      : `Predictability (${p.model}): ${pct(p.p_ai)} AI  perplexity ${p.perplexity.toFixed(1)}, burstiness ${p.burstiness.toFixed(2)}, ${pct(p.predictable_share)} of the text in highlighted sentences`);
  }
  if (res.windows) {
    const w = res.windows;
    console.log(w.pct === null ? `Turnitin-style windows: no score (${w.qualifying_words} words of prose, needs ${w.min_words})`
      : `Turnitin-style windows: ${w.shown} of ${w.qualifying_words} prose words`);
  }
}
