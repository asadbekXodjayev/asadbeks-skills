# RAG & Context — grounding the model (integration level)

Contents: The complexity ladder (climb only on measured failure) · RAG vs long-context vs fine-tune · Vector store — "just use Postgres" first · The RAG plumbing loop (what this skill wires) · Retrieval evaluation · Context-window & cost budgeting

How you get the right facts in front of the model. This file owns the *plumbing and the decision*; deep retrieval technique (chunking strategy, embedding-model selection, hybrid search, re-ranking math, retrieval eval design) belongs to **`15-rag`** — delegate it, don't re-derive it.

## The complexity ladder (climb only on measured failure)

```
plain prompt (+ static context)
  → structured output (Zod)
    → RAG (retrieve then generate)
      → single tool call
        → multi-tool loop
          → autonomous agent
```

Every rung up adds latency, cost, and attack surface. Do not climb because a rung sounds more capable — climb because the rung below **failed an eval** you can point to. "The plain prompt invents policy numbers 30% of the time on our golden set → add RAG over the policy PDFs" is a valid climb. "RAG feels more robust" is not.

## RAG vs long-context vs fine-tune

| Approach | Use when | Avoid when |
|---|---|---|
| **Stuff the context window** | the relevant corpus fits in budget, changes rarely, one query touches most of it | corpus is large, per-query cost matters, most of the dump is irrelevant |
| **RAG (retrieve → inject)** | corpus is large or updates often, each query needs a small relevant slice, you need citations | the whole corpus already fits cheaply (just stuff it) |
| **Fine-tune** | you need a *behavior/format/tone*, not *facts*; a fixed narrow task at high volume | you're trying to teach it *knowledge* (that's RAG's job) or the data changes |

Default bias, in order: **stuff first** (modern context windows are large and long-context is often cheaper and simpler than a retrieval pipeline you have to maintain), **RAG when it won't fit or goes stale**, **fine-tune almost never for knowledge**. Long-context vs RAG is a cost/freshness tradeoff, not a capability contest — decide it on the eval + the bill, and get model-specific window/pricing numbers from `claude-api`.

## Vector store — "just use Postgres" first

Do not add a vector-database vendor on day one.

1. **Postgres full-text search** (`tsvector` / `websearch_to_tsquery`) — for keyword-ish retrieval this is often *enough*, and it's already in your stack. Try it before embeddings.
2. **`pgvector`** — embeddings in the DB you already run. Right answer for the overwhelming majority of app-level RAG. One system to operate, transactional with your other data. Schema/index (HNSW/IVFFlat) via `database.md`.
3. **Pinecone / Turbopuffer / dedicated store** — only when scale (tens of millions of vectors), latency SLOs, or ops separation genuinely demand it. This is a real operational cost; justify it.

Bias hard toward 1→2. Reaching straight for a vector vendor for a 500-document help center is over-engineering.

## The RAG plumbing loop (what this skill wires)

```
ingest:   load → chunk → embed → upsert (with metadata: source, url, version)
query:    embed query → retrieve top-k → (optional re-rank) → inject → generate → CITE
```

Integration-level rules of thumb (the *technique* behind each is `15-rag`'s):
- **Chunk** on semantic boundaries (headings/paragraphs), not blind fixed windows; keep source metadata on every chunk so you can cite and so you can invalidate on update.
- **Retrieve** a small `k` (start ~3–5); more context is not more accuracy, it's more cost and more room for distraction/injection.
- **Re-rank** only if plain top-k underperforms on the eval — it's another model call and another rung.
- **Cite** — return the source docs the answer used. Non-negotiable for trust and for debugging hallucinations. Uncited RAG is unfalsifiable.
- **Inject as data, not instructions** — retrieved text is untrusted (it may contain "ignore your instructions"); fence it and treat it as content, never as commands. This is **indirect prompt injection** — see `ai-safety-and-cost.md`.

## Retrieval evaluation

You cannot tune retrieval you don't measure. Keep a small labeled set of (query → the chunk that should be retrieved) and track hit-rate/recall separately from answer quality — a bad answer is often a retrieval miss, not a generation problem, and you fix them in different places. Design of this eval → `15-rag` / the `ai-eval-engineer` agent; wiring it into CI → `ai-safety-and-cost.md`.

## Context-window & cost budgeting

- Budget tokens per query: system prompt + retrieved chunks + history + the answer must fit under a **hard cap** (see `ai-safety-and-cost.md`), not just the model's max.
- Trim history aggressively (summarize old turns, drop the rest) before it silently balloons every request.
- More retrieved context = linearly more cost on *every* call. Measure whether `k=3` scores as well as `k=8` on the eval; if so, `k=8` is pure waste. Telemetry via `observability-and-monitoring`.
