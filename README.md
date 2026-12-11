# asadbeks-skills

A structured, browsable archive of **167 Claude Code skills** — the full root-level `~/.claude/skills` collection, organized into 16 categories covering software engineering, AI/ML research, security, data science, scientific computing, and research writing.

Each skill is a self-contained folder with a `SKILL.md` (frontmatter `name` + `description` that Claude Code uses to auto-activate it) plus, where relevant, `references/`, `scripts/`, and `assets/`. Several categories are themselves curated multi-skill collections — most notably [`09-ai-ml-research-pipeline`](skills/09-ai-ml-research-pipeline/README.md), a 23-part taxonomy spanning the entire ML research lifecycle (tokenization → distributed training → RL post-training → evaluation → paper writing), and [`10-huggingface-ecosystem`](skills/10-huggingface-ecosystem/README.md), covering the Hugging Face Hub end to end.

## How to use these skills

Claude Code auto-discovers skills placed under `~/.claude/skills/<skill-name>/SKILL.md`. To install any skill from this repo:

```bash
cp -r skills/<category>/<skill-name> ~/.claude/skills/
```

For the multi-skill category folders (`09-ai-ml-research-pipeline/*`), copy the whole parent folder — each sub-skill inside has its own `SKILL.md` and is discovered independently.

## Categories

| # | Category | Skills | What it covers |
|---|---|---|---|
| 01 | [Orchestration & Meta](skills/01-orchestration-and-meta/README.md) | 14 | Skill routers, planning/thinking loops, multi-perspective deliberation, meta-skills for writing and dispatching skills |
| 02 | [Architecture & Planning](skills/02-architecture-and-planning/README.md) | 6 | Codebase structure, system-design diagrams, ADRs, feature flags, implementation plans |
| 03 | [Product Engineering](skills/03-product-engineering/README.md) | 6 | Backend and frontend umbrella skills, MCP servers, 3D (Three.js), mobile (SwiftUI, Flutter testing) |
| 04 | [DevOps, Infra & Shipping](skills/04-devops-infra-and-shipping/README.md) | 8 | Containers/IaC, CI/CD, git workflow, observability, performance, secrets hygiene, launch readiness |
| 05 | [Testing, Debugging & Quality](skills/05-testing-debugging-and-quality/README.md) | 8 | Root-cause debugging, TDD, the code-review lifecycle, clean code, QA automation, browser testing, accessibility audits |
| 06 | [Security & Compliance](skills/06-security-and-compliance/README.md) | 2 | Secure-by-default building, plus one umbrella for authorized security audits (pentest, red/blue team, static analysis, supply chain) |
| 07 | [Diagramming & Visual Design](skills/07-diagramming-and-visual-design/README.md) | 9 | Draw.io, Excalidraw, PlantUML, Mermaid, AI image/infographic/schematic generation, a Liquid Glass design system, a chart SOP |
| 08 | [Documents & Office Formats](skills/08-documents-and-office-formats/README.md) | 8 | Word, PowerPoint, Excel, PDF, Markdown conversion, LaTeX posters, venue templates |
| 09 | [AI/ML Research Pipeline](skills/09-ai-ml-research-pipeline/README.md) | 23 (98 sub-skills) | End-to-end ML research taxonomy: architecture → tokenization → fine-tuning → interpretability → distributed training → safety → RAG → agents → evaluation → paper writing |
| 10 | [Hugging Face Ecosystem](skills/10-huggingface-ecosystem/README.md) | 16 | Hub CLI, datasets, Spaces, ZeroGPU, Gradio, model training/eval, paper publishing |
| 11 | [Data Science & Scientific Computing](skills/11-data-science-and-scientific-computing/README.md) | 23 | DataFrames at scale, geospatial, plotting, stats/econometrics, survival analysis, biosignals, astronomy, MATLAB |
| 12 | [Quantum Computing](skills/12-quantum-computing/README.md) | 4 | Cirq, Qiskit, QuTiP, PennyLane |
| 13 | [ML Frameworks, Training & RL](skills/13-ml-frameworks-training-and-rl/README.md) | 12 | Transformers, PyTorch Lightning, TRL, graph neural nets, GPU optimization, RL/simulation libraries |
| 14 | [Research Writing & Publishing](skills/14-research-writing-and-publishing/README.md) | 20 | Literature search, citation management, hypothesis generation, peer review, scientific writing, grants, writing voice, AI-text check |
| 15 | [Misc Dev Tooling](skills/15-misc-dev-tooling/README.md) | 1 | The Pi terminal coding agent harness |
| 16 | [Investing Research](skills/16-investing-research/README.md) | 7 | A stock and IPO research desk: router with gates, IPO and stock analysis, market data scripts, macro backdrop, manipulation checks, portfolio sizing |

**Total: 167 top-level skills / 242 individual `SKILL.md` capability files.** (Last synced with my local `~/.claude/skills` on 2026-12-11.)

## Changes on 2026-12-11

Synced with my local collection after a clean-up that merged overlapping skills into umbrellas with linked files:

| New umbrella | Replaces |
|---|---|
| `backend` | backend-engineering, auth-and-authorization, api-and-interface-design, database-schema-designer, ai-app-engineering, stripe-integration-expert |
| `frontend` | frontend-ui-engineering, framer-motion, zustand, localization, api-communication |
| `debugging` | systematic-debugging, debugging-and-error-recovery |
| `code-review` | requesting-code-review, receiving-code-review, verification-before-completion, finishing-a-development-branch, doubt-driven-development |
| `security-audit` | the 8 `cybersec-*` and 5 `tob-*` skills |

- Retired: the `dart/` and `flutter/` groups (21 skills). They are still in this repo's git history.
- New: `skill-father`, `writing-universal-skills`, `writing-clean-code`, `liquid-glass-mono`, `dataviz-sop`, `voice-modes`, `humanizer`, and category 16 (seven investing research skills).
- Updated: 28 existing skills (among them `decider`, `arch`, `brainstorming`, `idea-loop`, `thinker`, `writing-plans`, `subagent-driven-development`).

## Licensing & attribution

This is a personal skill archive, not a single-authored work — skills here come from several sources: hand-written project skills, third-party skill packs (notably many `K-Dense Inc.`- and `Orchestra Research`-authored scientific/ML skills, and a Hugging Face-authored skill set), and skills bundling proprietary or third-party-licensed assets (e.g. `docx`, `pptx`, `xlsx` ship a `LICENSE.txt`; `plantuml` bundles the GPL-licensed `plantuml.jar`; `matlab` requires a MathWorks or GNU Octave license to execute). No single license is applied repo-wide — check each skill's `SKILL.md` frontmatter (`license:` field) and any bundled `LICENSE.txt` before reusing or redistributing its contents.

## Repo structure

```
asadbeks-skills/
├── README.md                          <- this file
└── skills/
    ├── 01-orchestration-and-meta/
    │   ├── README.md                  <- category index with descriptions
    │   ├── decider/SKILL.md
    │   ├── thinker/SKILL.md
    │   └── ...
    ├── 02-architecture-and-planning/
    ├── ...
    ├── 15-misc-dev-tooling/
    └── 16-investing-research/
```
