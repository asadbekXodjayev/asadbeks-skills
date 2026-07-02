# Deploy Targets — the platform ladder

Pick the **lowest tier that fits**. Climbing is a config change; unwinding an over-built platform is a project. Bias down hard. The single most common — and most expensive — mistake in this whole domain is reaching for a container (or a cluster) when the tier below would have carried the workload with a fraction of the ops burden.

## The scope classifier

Score the workload before choosing:

| Axis | Low → High |
|---|---|
| **Framework fit** | Next.js/static/edge → generic Node/Python HTTP → polyglot/multi-runtime |
| **Statefulness** | stateless request/response → background jobs/queues → long-lived connections, sticky state |
| **Service count** | one app → app + worker → many interdependent services |
| **Traffic / scale** | spiky-low → steady mid → high, multi-region, autoscale-critical |
| **Team ops capacity** | solo, no ops → small team → dedicated platform/SRE team |
| **Compliance / cloud lock** | none → "must be in our AWS/GCP account" → strict network/IAM isolation |

A single high axis rarely justifies a jump — it's the combination. "We might scale someday" is **not** a current axis. Provision for the traffic you have plus one tier of headroom, not for the IPO.

---

## Tier 1 — Managed platform (the default)

**Vercel** (house-stack default), **Netlify**, **Cloudflare Pages**.

- **Fits:** Next.js 15 App Router, static sites, edge-first apps, most frontends + light API routes. This is the correct answer for the majority of what the house stack builds.
- **You write:** nothing infra-shaped. `git push`, it builds and deploys. No Dockerfile, no `compose`, no Terraform.
- **Cost:** generous free/hobby tier; usage-based. Cheapest total cost of ownership because ops burden is ~zero.
- **Ops burden:** near zero — TLS, CDN, autoscale, preview deploys, rollbacks all handled.
- **Climb when:** you need a long-running process (WebSocket server, a worker that outlives a request), a runtime Vercel doesn't offer, a bundled managed DB in the same platform, or a hard "must live in our own cloud account" constraint. Serverless function limits (execution time, cold starts, no persistent socket) are the usual trigger.

**If Vercel fits, stop here and say so.** Do not write a Dockerfile the app will never need.

---

## Tier 2 — Container PaaS

**Fly.io**, **Railway**, **Render**.

- **Fits:** a long-running containerized server, background workers, a bundled Postgres/Redis, apps that need a persistent connection or a runtime the managed tier lacks — but nothing that needs orchestration.
- **You write:** a Dockerfile (see `docker.md`) + a thin platform manifest (`fly.toml`, `railway.json`, `render.yaml`).
- **Cost:** low-to-mid, priced on machine size/hours. Fly bills per-machine (good for scale-to-zero-ish, multi-region edge); Railway/Render are the simplest DX with a bundled DB.
- **Ops burden:** low — you own the image, the platform owns scheduling, TLS, networking, and usually a managed DB add-on.
- **Rough fit:** Fly.io → multi-region, apps wanting to run close to users, `fly deploy`. Railway → fastest "push and it runs with a DB" DX. Render → Heroku-like, predictable, good for standard web service + worker + cron.
- **Climb when:** you're already committed to a specific cloud and want that cloud's IAM/networking, or you need scale-to-zero billing on bursty traffic (Cloud Run), or you outgrow single-container simplicity but still don't need a cluster.

---

## Tier 3 — Managed containers (cloud-native)

**Google Cloud Run**, **AWS ECS on Fargate**.

- **Fits:** you're already in GCP/AWS, want fine-grained IAM, VPC networking, scale-to-zero (Cloud Run) or deep AWS integration (ECS/Fargate), and you run a handful of services — without operating a Kubernetes control plane.
- **You write:** a Dockerfile + IaC (Terraform/Pulumi — see `iac.md`) for the service, IAM, and networking.
- **Cost:** mid; pay-per-use. Cloud Run scales to zero (excellent for spiky/low-traffic services); Fargate is per-task vCPU/memory-second with no server management.
- **Ops burden:** medium — no nodes to patch, but you own IAM, VPC, load balancer, and secrets wiring.
- **Rough fit:** Cloud Run → request-driven containers, scale-to-zero, simplest managed-container DX in a cloud. ECS-Fargate → you're an AWS shop and want ALB/IAM/VPC-native containers without EKS.
- **Climb when:** you genuinely have many interdependent services, multiple teams deploying independently, complex traffic shaping (canary/blue-green across services), and the org has real platform/SRE capacity. That, and only that, is Kubernetes.

---

## Tier 4 — Kubernetes / Helm (justify it in writing)

**EKS / GKE / AKS** + **Helm** (or Kustomize).

- **Fits:** real scale — dozens of services, multiple teams, sophisticated rollout/traffic needs, a dedicated platform team to run it. A polyglot fleet where a shared orchestration substrate actually pays for itself.
- **Cost:** high — cluster control-plane fees + always-on nodes + the enormous hidden cost of the humans who operate it.
- **Ops burden:** high and permanent — upgrades, node pools, RBAC, network policies, ingress controllers, observability, the whole CNCF zoo.
- **Anti-pattern klaxon:** a solo dev or a 3-service app on Kubernetes is **over-engineering** and should be flagged as loudly as an insecure image. K8s solves a coordination-at-scale problem most apps do not have. "It's what real companies use" is cargo-culting, not a reason.
- **The rule:** never climb to Tier 4 without a written justification comparing it against Tier 3. If the justification is "future-proofing" or "resume-driven," the answer is Tier 2 or 3.

---

## Decision shortcut

- Next.js / static / edge, no long-running process → **Vercel**. Done.
- One container, maybe a worker + DB, want it simple → **Fly.io / Railway / Render**.
- Already in a cloud, want IAM/VPC/scale-to-zero, few services → **Cloud Run / ECS-Fargate**.
- Many services, many teams, real scale, an SRE team → **Kubernetes**. Write the justification.

When in doubt, drop one tier. The tier you don't operate is the tier that never pages you at 3am.
