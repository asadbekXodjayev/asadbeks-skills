# 04 — DevOps, Infra & Shipping

How code gets packaged, deployed, kept healthy in production, and shipped safely.

| Skill | Description |
|---|---|
| [`containerization-and-iac`](containerization-and-iac/SKILL.md) | How an app is packaged, provisioned, and shipped to a runtime — Dockerfiles, docker-compose for local dev, deploy targets (Fly/Railway/Render/Cloud Run/ECS/K8s), Terraform/Pulumi, least-privilege IAM. Biased against premature containerization/Kubernetes. |
| [`ci-cd-and-automation`](ci-cd-and-automation/SKILL.md) | Automates CI/CD pipeline setup — quality gates, test runners in CI, deployment strategies. |
| [`git-workflow-and-versioning`](git-workflow-and-versioning/SKILL.md) | Git workflow practices — committing, branching, conflict resolution, organizing parallel work streams. |
| [`using-git-worktrees`](using-git-worktrees/SKILL.md) | Use when starting feature work that needs isolation from the current workspace, or before executing a plan — sets up an isolated workspace via git worktree (or a native fallback). |
| [`finishing-a-development-branch`](finishing-a-development-branch/SKILL.md) | Use once implementation is complete and tests pass — presents structured options for merge, PR, or cleanup. |
| [`shipping-and-launch`](shipping-and-launch/SKILL.md) | Prepares production launches — pre-launch checklists, monitoring setup, staged rollout plans, rollback strategy. |
| [`observability-and-monitoring`](observability-and-monitoring/SKILL.md) | Makes a running app observable — logs/metrics/traces, error tracking, frontend RUM, SLOs/alerts. Cardinal rule: instrument only for questions you'll actually ask; every alert must be actionable. |
| [`performance-optimization`](performance-optimization/SKILL.md) | Optimizes application performance — Core Web Vitals, load times, profiling-driven bottleneck fixes. |
| [`env-secrets-manager`](env-secrets-manager/SKILL.md) | Environment-variable and secrets hygiene — auditing `.env` for committed secrets, credential rotation planning, missing-env-var incident debugging, hardening new projects against leakage. |
