# Infrastructure as Code

IaC exists to make infrastructure **reviewable, reproducible, and reversible** — a `git diff` and a `plan` instead of a memory of which buttons someone clicked in a console eight months ago. But IaC before you have infrastructure worth versioning is ceremony. Reach for it at the right moment, not reflexively.

## When NOT to IaC yet

- A **solo prototype on a managed platform** (Vercel/Fly/Railway): the platform CLI/dashboard *is* your IaC. One service, one environment, one person — a Terraform repo adds friction and buys nothing. `fly deploy` / a Vercel project is fine.
- **A single throwaway resource** you'll delete next week.

Adopt IaC the moment any of these becomes true: **more than one environment** (staging + prod), **more than one person** touching infra, **more than a couple of resources** with relationships between them, or **any compliance/audit** requirement. At that point the console becomes a liability — undocumented, unreviewable, un-reproducible drift — and code becomes the source of truth.

---

## Terraform vs Pulumi

| | **Terraform** (default) | **Pulumi** |
|---|---|---|
| Language | HCL (declarative DSL) | TypeScript / Python / Go (real languages) |
| Best when | standard infra, huge provider ecosystem, team knows HCL | you want types, loops, real abstractions, or your team lives in TS/Python |
| State | mature (remote backends, locking, workspaces) | similar model, backed by Pulumi service or self-managed |
| Ecosystem | the largest; every provider + a module registry | strong, smaller; can consume Terraform providers |
| Trade-off | HCL gets awkward for complex logic | more power = more ways to write clever, unreadable infra |

**Default to Terraform** — the ecosystem, the hiring pool, and the tooling maturity win for most teams. **Choose Pulumi** when the infra has real programmatic complexity (dynamic resource generation, tight typing with the app) and the team is already fluent in TS/Python. For the house stack (TS-native), Pulumi is a legitimate, ergonomic choice — not the default, but not a mistake.

---

## State management — get this right or lose everything

- **Remote backend with locking.** Terraform state records what really exists; two concurrent `apply`s against local or unlocked state corrupt it. Use S3 + DynamoDB lock, GCS, Terraform Cloud, or an equivalent. **Never commit `terraform.tfstate` to git** — it contains secrets in plaintext and can't be safely shared.
- **State is sensitive.** Treat the state file like a credential store, because it is one.
- **One state per environment.** Separate state (or workspaces) for staging vs prod so a staging apply can never touch prod.

## Structure: small, reviewable modules

Break infra into modules (`network`, `database`, `service`, `iam`) with clear inputs/outputs, composed per environment. A single 2000-line `main.tf` is the infra equivalent of a god component — nobody can review its `plan`. Small modules make diffs legible and reuse real.

## Least-privilege IAM (the part that gets people breached)

- **No `roles/owner`, no `AdministratorAccess`, no `"*"` on actions or resources.** Scope each role to exactly the actions on exactly the resources it needs.
- **A service gets its own identity** (service account / task role), not a shared human credential.
- **Public resources are deny-by-default.** An S3/GCS bucket is private unless there's an explicit, reviewed reason; block public ACLs at the account level. A public bucket is the single most common cloud leak — the SECURE gate exists largely to catch this.
- This is why the **SECURE gate is mandatory** for any IaC touching IAM or public-facing resources — pair with `security-and-hardening` + `env-secrets-manager` and the infra-reviewer agent.

---

## The destructive-change discipline

Infrastructure changes are not code changes — many are **irreversible**. A dropped database, a replaced (destroy-then-create) resource, a deleted bucket does not `git revert`.

```
plan   → generate the plan; READ IT LINE BY LINE
review  → a human reviews the plan in the PR; policy checks run in CI
         → any destroy (`-`) or replace (`-/+`) is a STOP sign
apply   → only after review; only from CI or a controlled context
verify  → confirm the resulting state matches intent; drift check
```

- **Read `plan` for `-` (destroy) and `-/+` (replace) markers.** A replace on a stateful resource (DB, volume) means data loss disguised as an update. Route these through **`code-review` (`doubt-driven.md`)** before apply — a wrong apply here is an incident, not a bug.
- **Reversibility:** prefer `create_before_destroy`, take a backup/snapshot before any destructive apply, and never let CI auto-apply a plan that destroys stateful resources without a human gate.
- **DB provisioning + migrations** coordinate with `backend` (`database.md`) and the db-migration-reviewer agent — provisioning the DB and migrating its schema are two different risk surfaces.

## Plan-review-in-CI + policy as code

Make safety mechanical, not aspirational:

- **`terraform plan` posted to the PR** as a required status — every infra change is reviewed as a diff before it can merge.
- **Policy scanners as required checks:** `tfsec` / `checkov` (misconfig + CIS benchmarks — public buckets, unencrypted volumes, wildcard IAM) and **OPA/Conftest** for custom org policy (e.g. "no resource without a `cost-center` tag"). Fail the build on violation.
- **Drift detection** on a schedule (`terraform plan` in CI, or Pulumi's equivalent) so someone's emergency console click gets flagged and reconciled instead of silently rotting.

## Checklist

- IaC adopted only once infra is real (multi-env / multi-person / multi-resource); prototype stays on the platform CLI.
- Terraform (default) or Pulumi (typed/complex) — chosen deliberately.
- Remote state + locking; state never in git; separate state per environment.
- Small modules, legible `plan`.
- Least-privilege IAM; no wildcard admin; public resources explicitly denied by default.
- `plan → review → apply` with policy checks (tfsec/checkov/OPA) as required CI gates.
- Destructive/replace changes routed through `code-review` (`doubt-driven.md`) + backup before apply.
- Drift detection scheduled.
