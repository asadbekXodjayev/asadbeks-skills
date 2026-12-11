# Skill Catalogue

Full list of installed skills, grouped by domain. Decider reads this to map situations to skills.
Each entry: `skill-name` — when to pick it.

---

## Role mapping (for the role-staged pipeline)

Decider's pipeline is `PLAN → EXECUTE → [SECURE/A11Y/PERF] → REVIEW → TEST → VERIFY`. Which skills fill each role:

- **PLAN** — `thinker` (full scoping/spec) · `writing-plans` / `executing-plans` (plan already exists)
- **EXECUTE** — the domain skill(s): `frontend`, `backend`, `containerization-and-iac` (packaging/deploy), `observability-and-monitoring` (telemetry), `debugging` (for bugs), etc.
- **SECURE** *(gate)* — `security-and-hardening` (new code) · `security-audit` (`web-pentest.md`) (auditing existing code) · `env-secrets-manager` / `tob-*` (secrets / supply chain)
- **A11Y** *(gate)* — `a11y-audit`
- **PERF** *(gate)* — `performance-optimization` (+ `browser-testing-with-devtools` to measure)
- **REVIEW** *(always)* — `code-review` (bug + cleanup hunt) · `simplify` (cleanup-only) · `code-review` (`doubt-driven.md`) (high-stakes adversarial check before REVIEW)
- **TEST** *(always)* — `test-driven-development` · `qa-tester` · `qa-automation-engineer` (suite handoff)
- **VERIFY** *(always)* — `verify` · `run` · `code-review` (`verify.md`)

REVIEW → TEST → VERIFY are the mandatory closing trio for any code change; SECURE/A11Y/PERF are mandatory only when the surface matches.

---

## Meta / Orchestration
- `thinker` — raw idea needs developing, pressure-testing, or a Technical Spec before any build; full idea→spec→build pipeline
- `decider` — meta-routing decision; use standalone when unsure which skill to invoke
- `autoskill` — passively detect repeated workflows (via screenpipe) and draft new skills for them
- `skill-father` — create, update, audit or merge a skill by hand against the skill standard; also `writing-skills` / `writing-universal-skills` for the general authoring craft

---

## Thinking & Research
- `brainstorming` — open-ended creative ideation, generating diverse options or approaches
- `what-if-oracle` — stress-testing an idea through hypothetical scenarios and edge cases
- `consciousness-council` — multi-perspective debate (simulates N distinct viewpoints)
- `market-research-reports` — competitive landscape, market sizing, industry analysis

---

## Investing (route through `invest-desk`)
Not a code task: no Role Ledger. Any request about researching, choosing, sizing or monitoring stocks or IPOs goes to `invest-desk`, which runs its own Desk Ledger and gates.
- `invest-desk` — router for all investing work: names the task, runs the stages, enforces sourced numbers, red-flag and manipulation checks, bear case, skeptic review and the report lint
- `market-data` — any price, filing, deal term or macro figure with its source; the citation rules; IPO calendar, SEC EDGAR, prices, halts and FRED scripts
- `ipo-research` — IPO universe scan, screen to a shortlist, prospectus (S-1/F-1/424B4) red flags, lock-up and quiet-period dates, base rates
- `stock-analysis` — fundamentals, peer set and multiples, bull and bear case, thesis record, earnings review for any listed company
- `portfolio-risk` — split between established holdings and an IPO sleeve, position sizes and caps, stress test, sell rules, watchlist and journal
- `macro-economics` — rates, credit, volatility, index trends and IPO-market temperature from dated sources; no forecasts
- `manipulation-watch` — pump-and-dump, small-IPO ramp-and-dump, chat-group tips, dilution machines; timing around an IPO; latest regulator warnings
- Agents (in `~/.claude/agents/`): `invest-scout` (universe), `invest-analyst` (one company card), `invest-skeptic` (cold review of a report)

---

## AI / ML — Core Concepts (numbered series from K-Dense-AI)
- `01-model-architecture` — neural net architecture design (transformers, CNNs, SSMs, MoE)
- `02-tokenization` — tokenization schemes, vocabulary design, BPE, SentencePiece
- `03-fine-tuning` — supervised fine-tuning (SFT), instruction tuning, domain adaptation
- `04-mechanistic-interpretability` — circuits, features, probing, activation analysis
- `05-data-processing` — dataset cleaning, deduplication, filtering, formatting for training
- `06-post-training` — RLHF, RLAIF, DPO, reward modeling, constitutional AI
- `07-safety-alignment` — AI safety research, alignment techniques, red-teaming, robustness
- `08-distributed-training` — multi-GPU/multi-node training, FSDP, DeepSpeed, ZeRO
- `09-infrastructure` — ML infra, compute clusters, job scheduling, storage, CI for ML
- `10-optimization` — learning rate schedules, gradient clipping, mixed precision
- `11-evaluation` — model evaluation, benchmarks, evals design, leaderboard analysis
- `12-inference-serving` — vLLM, TGI, batching, quantization, latency optimization
- `13-mlops` — ML pipelines, experiment tracking (MLflow/W&B), model registry, CI/CD for ML
- `14-agents` — LLM agent architectures, tool use, memory, planning loops, multi-agent systems
- `15-rag` — retrieval-augmented generation: chunking, embeddings, vector stores, re-ranking
- `16-prompt-engineering` — prompt design, few-shot, chain-of-thought, structured output
- `17-observability` — model monitoring, drift detection, logging predictions, alerting
- `18-multimodal` — vision-language models, image+text tasks, audio-text, multimodal datasets
- `19-emerging-techniques` — cutting-edge ML: state spaces, sparse attention, test-time compute

---

## AI / ML — Research & Writing
- `20-ml-paper-writing` — writing ML research papers (NeurIPS/ICML/ICLR style)
- `21-research-ideation` — generating novel research hypotheses and experimental designs
- `22-agent-native-research-artifact` — structured research artifacts from agent-driven research
- `0-autoresearch-skill` — fully automated research pipeline: retrieve → synthesize → report
- `hypogenic` — hypothesis generation from observations or literature gaps
- `hypothesis-generation` — structured hypothesis generation for experiments or proposals
- `hugging-science` — HuggingFace-specific science: papers, datasets, model cards, community eval
- `literature-review` — systematic literature search, summarizing prior work, gap analysis
- `scientific-brainstorming` — creative scientific ideation, research directions, experimental angles
- `scientific-critical-thinking` — critique, falsification, identifying flaws in reasoning/methodology
- `paper-lookup` — finding, retrieving, and summarizing academic papers
- `paperzilla` — bulk paper analysis, meta-analysis, systematic review at scale
- `citation-management` — managing references, BibTeX, Zotero, citation formatting
- `peer-review` — structured peer review of draft papers (reviewer comments, scores)
- `research-grants` — grant proposal writing (NSF/NIH/ERC style)
- `research-lookup` — quick lookup of facts, authors, venues, or concepts from literature
- `scholar-evaluation` — evaluating research quality, citation impact, contribution assessment
- `venue-templates` — conference/journal submission templates and formatting
- `open-notebook` — reproducible research notebooks: literate programming, experiment logs

---

## HuggingFace Ecosystem
- `hf-cli` — HuggingFace CLI: upload/download models and datasets, repo management
- `huggingface-best` — HuggingFace best practices: model cards, licenses, versioning
- `huggingface-community-evals` — community evaluation: Open LLM Leaderboard, custom evals
- `huggingface-datasets` — loading, streaming, processing HuggingFace Datasets
- `huggingface-gradio` — building Gradio demos and HuggingFace Spaces UIs
- `huggingface-llm-trainer` — training LLMs with HuggingFace Trainer API
- `huggingface-local-models` — running models locally with transformers, llama.cpp, Ollama
- `huggingface-lora-space-builder` — LoRA fine-tuning + deploying to HF Spaces
- `huggingface-paper-publisher` — publishing papers to HuggingFace Papers/Daily Papers
- `huggingface-papers` — browsing, summarizing, and discussing HuggingFace Papers
- `huggingface-spaces` — creating and deploying HuggingFace Spaces apps
- `huggingface-tool-builder` — building HuggingFace Tools for agents
- `huggingface-trackio` — experiment tracking with HuggingFace TrackIO
- `huggingface-vision-trainer` — training vision models (ViT, CLIP, DETR) with HF
- `huggingface-zerogpu` — using ZeroGPU for free GPU inference on HF Spaces
- `transformers` — HuggingFace transformers library: pipelines, tokenizers, model loading
- `transformers-js` — running HuggingFace models in the browser/Node.js
- `trl-training` — TRL library: RLHF, DPO, PPO, reward model training
- `train-sentence-transformers` — fine-tuning sentence-transformers for embeddings/similarity

---

## Python ML / Data Libraries
- `scikit-learn` — classical ML: classification, regression, clustering, pipelines, GridSearchCV
- `scikit-survival` — survival analysis: Cox PH, random survival forests
- `pytorch-lightning` — structured PyTorch training with Lightning: Trainer, LightningModule
- `stable-baselines3` — reinforcement learning: PPO, SAC, DQN, custom environments
- `torch-geometric` — graph neural networks: GCN, GAT, GraphSAGE, link prediction
- `statsmodels` — statistical modelling: OLS, GLM, ARIMA, VAR, hypothesis tests
- `shap` — model explainability: SHAP values, feature importance, summary/waterfall plots
- `dask` — parallel/distributed dataframes and arrays; scaling pandas/numpy
- `polars` — high-performance DataFrames in Rust/Python (faster than pandas)
- `geopandas` — geospatial data analysis: shapefiles, spatial joins, projections
- `networkx` — graph analysis: centrality, communities, shortest paths, graph algorithms
- `neurokit2` — biosignal processing: ECG, EEG, PPG, EDA, physiological data
- `pymoo` — multi-objective optimization: NSGA-II, NSGA-III, Pareto fronts
- `pymc` — probabilistic programming, Bayesian inference, MCMC, variational inference
- `simpy` — discrete-event simulation for queueing, logistics, or process modelling
- `umap-learn` — dimensionality reduction: UMAP, visualization of high-dim embeddings
- `vaex` — lazy out-of-core DataFrames for billion-row datasets
- `zarr-python` — chunked, compressed N-dimensional arrays for large scientific datasets
- `timesfm-forecasting` — Google TimesFM: foundation model for time series forecasting
- `aeon` — time series ML: classification, clustering, regression, transformation
- `matplotlib` — matplotlib: figure customization, subplots, styles, animations
- `seaborn` — seaborn: statistical visualizations, heatmaps, pair plots

---

## Scientific / Domain Computing
- `astropy` — astronomy: FITS files, coordinates, units, sky catalogs, cosmology
- `matlab` — MATLAB: numerical computation, signal processing, control systems
- `sympy` — symbolic math: algebra, calculus, differential equations, LaTeX output

---

## Quantum Computing
- `pennylane` — quantum ML, variational circuits, QNode, differentiable quantum computing
- `qiskit` — IBM Quantum: circuits, transpilation, noise models, quantum algorithms
- `qutip` — quantum optics: open quantum systems, master equations, density matrices
- `cirq` — Google Cirq: quantum circuits, gates, simulation

---

## Data Science & Statistics
- `exploratory-data-analysis` — EDA: distributions, correlations, missing data, profiling
- `statistical-analysis` — hypothesis testing, ANOVA, regression, Bayesian stats, effect sizes

---

## Visualization & Scientific Output
- `dataviz-sop` — the SOP for ANY chart, graph, plot, dashboard, map or figure showing data: question → data type → form (data-to-viz / FT vocabulary) → integrity → design → titles → accessibility → critique; also reviewing someone's chart. Runs first; hands rendering to `dataviz`
- `scientific-visualization` — publication-quality figures: matplotlib, plotly, seaborn, design
- `scientific-schematics` — technical diagrams: model architectures, experimental setups
- `scientific-slides` — slide decks for research talks (conference presentations)
- `infographics` — visual summaries and infographic design for non-technical audiences

---

## Architecture & Diagramming
- `arch` — code & file STRUCTURE decisions: folder layout, where new files/features live, structure assessment + red/yellow flags, fitting architecture to scope (flat → feature-first → FSD), safe reversible restructuring/migration. Distinct from `sys-design` (which draws the system topology); `arch` decides how the code is organized. Pairs with `sys-design` to visualize the result.
- `sys-design` — system design, architecture decisions, service boundaries, data flow (always pair with excalidraw-diagram)
- `excalidraw-diagram` — Excalidraw diagrams: flows, architecture, concept maps (PNG output; always pair with sys-design)
- `draw-io` — Draw.io / diagrams.net diagrams: flowcharts, entity-relationship, UML
- `plantuml` — PlantUML: sequence, class, component, activity, C4 diagrams
- `markdown-mermaid-writing` — Mermaid.js diagrams embedded in Markdown

---

## Documents & Presentations
- `docx` — Word documents: reports, memos, contracts, structured text
- `pptx` — PowerPoint presentations: slides, charts, formatting
- `pptx-posters` — academic/conference poster layouts in PowerPoint
- `latex-posters` — academic posters in LaTeX/Beamer (NeurIPS/ICML poster format)
- `xlsx` — Excel spreadsheets: formulas, pivot tables, charts, data cleaning
- `pdf` — PDF handling: read, merge, extract text, create, fill forms
- `markitdown` — converting documents (PDF, DOCX, etc.) to clean Markdown
- `pyzotero` — Zotero API: manage references, export citations, sync library
- `voice-modes` — how Claude writes new text: teacher (explain), human (in the user's voice), researcher (claims with sources)
- `humanizer` — score an existing English text for AI writing (likelihood %, AI-like share, flagged sentences with reasons) and rewrite it to read as human while keeping every fact; not a code task, no Role Ledger

---

## Security
- `security-and-hardening` — writing NEW code securely (input validation, CORS, SSRF, secrets, LLM output trust, STRIDE); pair with `security-audit` (`web-pentest.md`) for auditing existing code
- `env-secrets-manager` — secrets hygiene: leaked-secret detection, key rotation, pre-commit, GH Actions OIDC
- `security-audit` — authorized security testing umbrella: `web-pentest.md` (OWASP web vulns), `audit-method.md` (context before hunting), `static-analysis.md` (CodeQL/Semgrep/SARIF + custom rules), `supply-chain.md` (dependency risk), `second-opinion.md` (cross-model review), `vuln-scanning.md` (CVE/CVSS), `ad-acl.md` (AD ACL abuse), `android-malware.md`, `api-log-forensics.md`, `blue-team.md` (hardening/detection), `incident-response.md`, `recon-osint.md`
- `security-audit` (`recon-osint.md`) — OSINT, passive recon, threat intelligence, footprinting

---

## Mobile & Frontend
- `flutter-tester` — Flutter testing: widget tests, integration tests, golden tests
- `swiftui-pro` — SwiftUI: iOS/macOS UI, view composition, state, animations
- `frontend` — umbrella for web UI: components, layout, design/style, Zustand, data fetching + auth tokens, Framer Motion, i18n (linked files: build, design, state-zustand, data-fetching, motion, i18n)
- `frontend-design` — aesthetic direction: typography, visual hierarchy, anti-AI-slop design (plugin: `frontend-design:frontend-design`; pair with `frontend`)
- `liquid-glass-mono` — monochrome iOS Liquid Glass design system: tokens, glass material (rim, sheen, Chromium edge refraction), components with grabbed/drop-target states, floating tab bar, spring motion, tested kanban starter; React/Next/Tailwind v3+v4/shadcn wiring (pair with `frontend`)
- `threejs` — 3D / WebGL / WebGPU: Three.js, react-three-fiber, shaders, glTF, post-processing
- `a11y-audit` — WCAG 2.2 A/AA accessibility: scan, fix, verify, CI a11y

---

## Web / Full-stack Engineering
- `backend` — umbrella for the server side: surface/layering, validation + errors, jobs, webhooks, API contract (`api-design.md`), database (`database.md`), auth (`auth.md`), LLM features (`ai-features.md`), Stripe (`payments-stripe.md`)
- `observability-and-monitoring` — application/service telemetry (logs, metrics, traces, error tracking, RUM) for web apps/APIs/jobs; SLOs & actionable alerts; PII/secret redaction at emit. NOT ML/model monitoring (that's `17-observability`); NOT the perf fix (that's `performance-optimization`)
- `containerization-and-iac` — packaging & provisioning: Dockerfiles (Next.js standalone, multi-stage, non-root), docker-compose local parity, deploy-target choice (Vercel → container PaaS → managed containers → K8s), Terraform/Pulumi. Strong anti-premature-container/K8s bias; destructive infra changes gated by `code-review` (`doubt-driven.md`)
- `feature-flags-architect` — feature flags: rollout, kill switch, flag debt/cleanup, gradual ramp
- `env-secrets-manager` — .env / secrets hygiene: leak detection, rotation, pre-commit, OIDC
- `mcp-server-builder` — building MCP servers (scaffold from OpenAPI, TS/Python templates, hardening)
- `security-and-hardening` — writing new code securely: input validation, CORS, SSRF, secrets, STRIDE
- `performance-optimization` — Core Web Vitals (LCP/INP/CLS), bundle size, profiling, load times
- `browser-testing-with-devtools` — live browser inspection via Chrome DevTools MCP: DOM, console, network, perf trace
- `ci-cd-and-automation` — CI/CD pipelines, quality gates, test runners in CI, deploy strategies
- `shipping-and-launch` — pre-launch checklist, staged rollout, monitoring, rollback plan
- `git-workflow-and-versioning` — commits, branching, conflicts, semver, parallel work streams
- `documentation-and-adrs` — ADRs and docs that record the "why" of decisions and public-API changes
- `context-engineering` — configuring rules files and session context for a project

---

## Development Workflow
- `debugging` — root cause before fix: four phases, rules, plus `triage.md` (non-repro, flaky, CI-only, bisect, error-type tables), tracing, defense-in-depth, condition-based waiting
- `code-review` (`doubt-driven.md`) — adversarial fresh-context review of high-stakes/irreversible/security-sensitive decisions
- `test-driven-development` — TDD: red/green/refactor, test design, coverage
- `qa-tester` — comprehensive QA: feature testing, edge cases, browser console, screenshots
- `browser-testing-with-devtools` — live runtime inspection via Chrome DevTools MCP (DOM, console, network, perf)
- `git-workflow-and-versioning` — commit hygiene, branching, conflicts, semver
- `idea-loop` — autonomous idea→complete-app loop (brainstorm → spec → plan → build, end to end)
- `subagent-driven-development` — orchestrating parallel Claude agents for development
- `dispatching-parallel-agents` — spawning and coordinating parallel agent tasks
- `executing-plans` — executing a written plan step-by-step with checkpoints
- `writing-plans` — writing detailed technical implementation plans
- `code-review` (`finish-branch.md`) — branch cleanup, squash, PR description, merge checklist
- `code-review` (`receiving.md`) — responding to code review comments, addressing feedback
- `code-review` (`requesting.md`) — writing good PR descriptions, highlighting risk areas
- `using-git-worktrees` — Git worktrees for parallel feature branches without stashing
- `using-superpowers` — meta-skill: leveraging Claude's full capability set
- `code-review` (`verify.md`) — checklist verification before marking a task done
- `pi-agent` — Pi agent pattern: parallel investigation by multiple independent agents
- `qa-automation-engineer` — orchestrates the QA skill bundle (TDD, qa-tester, a11y-audit, CI gates) for a whole testing setup
- `writing-clean-code` — function/module-level readability: naming, control flow, duplication, error handling

---

## ML Platform / Cloud
- `modal` — Modal.com: serverless GPUs, batch jobs, Python function deployment
- `optimize-for-gpu` — GPU optimization: memory layout, kernel fusion, profiling, batching
- `pufferlib` — PufferLib: reinforcement learning environment wrapping and scaling

---

## Geospatial
- `geomaster` — advanced geospatial analysis, mapping, GIS beyond basic geopandas

---

## Productivity & Writing
- `writing-skills` — general writing quality: clarity, structure, tone, editing
- `scientific-writing` — academic paper prose: structure, rigor, methods/results sections
- `documentation-and-adrs` — ADRs and decision/context docs for the codebase
- `context-engineering` — project context + rules-file setup for better agent output

---

## Misc
- `generate-image` — AI image generation via API

---

## Plugin command-skills (not in the skills/ dir, but invocable)
These live in installed plugins, not as standalone skill folders. Reach for them when relevant:
- `deep-research` — fan-out multi-source, fact-checked web research with a cited report
- `frontend-design:frontend-design` — distinctive visual design direction for new/reshaped UI
- `figma:*` — Figma integration: generate designs, diagrams, libraries, code-connect, SwiftUI
- `code-review` — review the current diff for correctness bugs + cleanups (effort tiers; `--fix`/`--comment`)
- `simplify` — apply reuse/simplification/efficiency cleanups to the changed code (no bug hunting)
- `verify` — run the real app and observe behavior to confirm a change works
- `run` — launch/drive the project's app (CLI/server/TUI/Electron/browser/library)
- `great-cto:*` — SDLC suite (spec, prd, rfc, audit, release, sec, oncall, cost, migrate…); use when running that workflow
