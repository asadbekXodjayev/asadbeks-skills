# Skill Catalogue

Full list of installed skills, grouped by domain. Decider reads this to map situations to skills.
Each entry: `skill-name` — when to pick it.

---

## Role mapping (for the role-staged pipeline)

Decider's pipeline is `PLAN → EXECUTE → [SECURE/A11Y/PERF] → REVIEW → TEST → VERIFY`. Which skills fill each role:

- **PLAN** — `thinker` (full scoping/spec) · `writing-plans` / `executing-plans` (plan already exists)
- **EXECUTE** — the domain skill(s): `frontend-ui-engineering`, `zustand`, `framer-motion`, `api-communication`, `api-and-interface-design`, `backend-engineering`, `auth-and-authorization`, `ai-app-engineering`, `localization`, `database-schema-designer`, `stripe-integration-expert`, `containerization-and-iac` (packaging/deploy), `observability-and-monitoring` (telemetry), `systematic-debugging` / `debugging-and-error-recovery` (for bugs), etc.
- **SECURE** *(gate)* — `security-and-hardening` (new code) · `cybersec-web-security` (auditing existing code) · `env-secrets-manager` / `tob-*` (secrets / supply chain)
- **A11Y** *(gate)* — `a11y-audit`
- **PERF** *(gate)* — `performance-optimization` (+ `browser-testing-with-devtools` to measure)
- **REVIEW** *(always)* — `code-review` (bug + cleanup hunt) · `simplify` (cleanup-only) · `doubt-driven-development` (high-stakes adversarial check before REVIEW)
- **TEST** *(always)* — `test-driven-development` · `qa-tester` · `qa-automation-engineer` (suite handoff)
- **VERIFY** *(always)* — `verify` · `run` · `verification-before-completion`

REVIEW → TEST → VERIFY are the mandatory closing trio for any code change; SECURE/A11Y/PERF are mandatory only when the surface matches.

---

## Meta / Orchestration
- `thinker` — raw idea needs developing, pressure-testing, or a Technical Spec before any build; full idea→spec→build pipeline
- `decider` — meta-routing decision; use standalone when unsure which skill to invoke
- `autoskill` — create a new custom skill from scratch

---

## Thinking & Research
- `brainstorming` — open-ended creative ideation, generating diverse options or approaches
- `what-if-oracle` — stress-testing an idea through hypothetical scenarios and edge cases
- `consciousness-council` — multi-perspective debate (simulates N distinct viewpoints)
- `market-research-reports` — competitive landscape, market sizing, industry analysis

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

---

## Security
- `security-and-hardening` — writing NEW code securely (input validation, CORS, SSRF, secrets, LLM output trust, STRIDE); pair with cybersec-web-security for auditing existing code
- `env-secrets-manager` — secrets hygiene: leaked-secret detection, key rotation, pre-commit, GH Actions OIDC
- `cybersec-web-security` — web vulnerabilities: XSS, SQLi, CSRF, SSRF, OWASP Top 10
- `tob-audit-context` — security audit context: Trail of Bits methodology, scoping
- `tob-static-analysis` — static analysis: CodeQL, Semgrep scans, SARIF, triage
- `tob-semgrep` — writing custom Semgrep rules for code pattern detection
- `tob-supply-chain` — supply chain security: dependency risks, SBOMs, typosquatting
- `tob-second-opinion` — second opinion on a security finding before escalating
- `cybersec-vuln-scanner` — vulnerability scanning, CVE analysis, patch prioritization
- `cybersec-ad-acl` — Active Directory, ACL abuse, privilege escalation, BloodHound
- `cybersec-android-malware` — Android APK analysis, malware reverse engineering
- `cybersec-api-logs` — API gateway / access log forensics, anomaly detection
- `cybersec-blue-team` — SOC, detection engineering, SIEM rules, defense hardening
- `cybersec-incident-response` — IR: containment, forensics, timeline, postmortem
- `cybersec-recon-osint` — OSINT, passive recon, threat intelligence, footprinting

---

## Mobile & Frontend
- `flutter` — Flutter app development: widgets, state, navigation, platform channels
- `flutter-tester` — Flutter testing: widget tests, integration tests, golden tests
- `swiftui-pro` — SwiftUI: iOS/macOS UI, view composition, state, animations
- `frontend-ui-engineering` — building production-quality UI components/layouts/state (the default for building UI)
- `frontend-design` — aesthetic direction: typography, visual hierarchy, anti-AI-slop design (plugin: `frontend-design:frontend-design`; pair with frontend-ui-engineering)
- `framer-motion` — Framer Motion / motion animations in React
- `threejs` — 3D / WebGL / WebGPU: Three.js, react-three-fiber, shaders, glTF, post-processing
- `zustand` — Zustand state management: stores, middleware, persist, devtools
- `a11y-audit` — WCAG 2.2 A/AA accessibility: scan, fix, verify, CI a11y
- `localization` — i18n/L10n: translation workflows, locale files, RTL support

---

## Web / Full-stack Engineering
- `api-and-interface-design` — designing APIs, endpoints, contracts, type boundaries between modules (the *contract*, not the implementation)
- `api-communication` — client data layer: typed HTTP wrapper, TanStack Query, auth/refresh tokens, error/loading/empty states
- `backend-engineering` — the server *implementation* behind a contract: Route Handlers vs Server Actions, thin-handler→service→repository layering, boundary validation (Zod), error taxonomy, background jobs/queues/cron, idempotency, webhook receivers. Owns server logic; routes contract→`api-and-interface-design`, schema→`database-schema-designer`, client→`api-communication`, auth→`auth-and-authorization`
- `auth-and-authorization` — identity & access: provider choice (Auth.js v5 / Clerk / Supabase / Lucia / WorkOS), sessions vs JWT, refresh, RBAC/ABAC/multi-tenant, SSO/SAML/SCIM, passkeys/MFA, deny-by-default server-side authorization, auth hardening. SECURE gate always mandatory
- `ai-app-engineering` — wiring an LLM feature into a web product: Vercel AI SDK, streaming UIs, provider plumbing/fallback, tool-calling loops, RAG at integration level, prompt-injection/cost/eval. Delegates deep technique to `15-rag`/`14-agents`/`16-prompt-engineering`/`12-inference-serving` and model specifics to `claude-api`. SECURE gate mandatory (untrusted model output)
- `observability-and-monitoring` — application/service telemetry (logs, metrics, traces, error tracking, RUM) for web apps/APIs/jobs; SLOs & actionable alerts; PII/secret redaction at emit. NOT ML/model monitoring (that's `17-observability`); NOT the perf fix (that's `performance-optimization`)
- `containerization-and-iac` — packaging & provisioning: Dockerfiles (Next.js standalone, multi-stage, non-root), docker-compose local parity, deploy-target choice (Vercel → container PaaS → managed containers → K8s), Terraform/Pulumi. Strong anti-premature-container/K8s bias; destructive infra changes gated by `doubt-driven-development`
- `database-schema-designer` — ERDs, schema normalization, table relationships, migrations
- `stripe-integration-expert` — Stripe/payments: subscriptions, webhooks, idempotency, proration, billing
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
- `systematic-debugging` — structured debugging for reproducible bugs: reproduce → isolate → root cause → fix
- `debugging-and-error-recovery` — triage of non-reproducible bugs, error-type tables, git bisect, untrusted-error-output safety
- `doubt-driven-development` — adversarial fresh-context review of high-stakes/irreversible/security-sensitive decisions
- `test-driven-development` — TDD: red/green/refactor, test design, coverage
- `qa-tester` — comprehensive QA: feature testing, edge cases, browser console, screenshots
- `browser-testing-with-devtools` — live runtime inspection via Chrome DevTools MCP (DOM, console, network, perf)
- `git-workflow-and-versioning` — commit hygiene, branching, conflicts, semver
- `idea-loop` — autonomous idea→complete-app loop (brainstorm → spec → plan → build, end to end)
- `subagent-driven-development` — orchestrating parallel Claude agents for development
- `dispatching-parallel-agents` — spawning and coordinating parallel agent tasks
- `executing-plans` — executing a written plan step-by-step with checkpoints
- `writing-plans` — writing detailed technical implementation plans
- `finishing-a-development-branch` — branch cleanup, squash, PR description, merge checklist
- `receiving-code-review` — responding to code review comments, addressing feedback
- `requesting-code-review` — writing good PR descriptions, highlighting risk areas
- `using-git-worktrees` — Git worktrees for parallel feature branches without stashing
- `using-superpowers` — meta-skill: leveraging Claude's full capability set
- `verification-before-completion` — checklist verification before marking a task done
- `pi-agent` — Pi agent pattern: parallel investigation by multiple independent agents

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
- `localization` — i18n/L10n: translation workflows, locale files, RTL support
- `documentation-and-adrs` — ADRs and decision/context docs for the codebase
- `context-engineering` — project context + rules-file setup for better agent output

---

## Misc
- `generate-image` — AI image generation via API
- `dart` — Dart programming language (used with Flutter)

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
