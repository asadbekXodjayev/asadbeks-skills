# Compose & Local Parity

`docker-compose` has one job: give the whole team **one command** (`docker compose up`) that boots the app plus its backing services — Postgres, Redis, a queue — in a configuration close enough to prod that "works on my machine" stops being a phrase. It is a *local development* tool. It is not a production orchestrator and should not pretend to be.

## The canonical local stack

```yaml
# docker-compose.yml
services:
  app:
    build: .
    ports: ["3000:3000"]
    env_file: .env.local          # dev-only secrets, never prod creds
    depends_on:
      db:    { condition: service_healthy }
      redis: { condition: service_healthy }
    develop:
      watch:                       # hot-reload source into the container
        - { action: sync, path: ./src, target: /app/src }
        - { action: rebuild, path: package.json }

  db:
    image: postgres:16
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: devpassword       # dev-only, not a real secret
      POSTGRES_DB: app_dev
    ports: ["5432:5432"]
    volumes: ["pgdata:/var/lib/postgresql/data"]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app -d app_dev"]
      interval: 5s
      timeout: 3s
      retries: 5

  redis:
    image: redis:7
    ports: ["6379:6379"]
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 5

  worker:                          # background/queue consumer, same image
    build: .
    command: ["node", "worker.js"]
    env_file: .env.local
    depends_on:
      redis: { condition: service_healthy }

volumes:
  pgdata:
```

---

## The rules that make it work

- **Healthcheck-gated `depends_on`.** `depends_on` alone only waits for the container to *start*, not to be *ready*. Without `condition: service_healthy`, the app races Postgres and crash-loops on boot. The healthcheck is the fix — always pair them.
- **Named volumes for stateful data.** `pgdata` survives `compose down`; without it, every restart wipes the DB. Use `docker compose down -v` deliberately when you *want* a clean slate.
- **One default network.** Compose puts every service on a shared network automatically; reach other services by service name (`db`, `redis`), not `localhost`. Inside the app container the DB host is `db`, not `127.0.0.1`.
- **`.env.local` carries dev-only secrets.** Commit `.env.example` (keys, no values); git-ignore `.env.local`. **Never put production credentials in a compose file or a committed env file** — hand secrets hygiene to `env-secrets-manager`.
- **Same image as prod, different config.** The `app`/`worker` build from the same Dockerfile you'll ship; only env and mounts differ. That's what "parity" means — identical binary, environment-supplied config.
- **`develop.watch`** (Compose's built-in sync) gives hot reload without bind-mounting your whole repo and fighting node_modules platform mismatches.

---

## Dev/prod parity without prod secrets

Parity is about the *shape* of the environment (same Postgres major version, same Redis, same env-var names), not the *values*. The app reads `DATABASE_URL`, `REDIS_URL`, etc. from the environment in every environment; only what's injected changes. This is the twelve-factor line: config lives in the environment, never in the image. A dev DB with a throwaway password and a prod DB behind IAM look identical to the app because both arrive as `DATABASE_URL`.

Pin service image versions to match prod (`postgres:16`, not `postgres:latest`) — a local `postgres:17` that behaves differently from prod's `16` defeats the entire point.

---

## When compose is enough — and when you're done

If the target is a managed platform (Vercel) or a container PaaS, **compose for local + the platform for prod is the complete infra story.** You do not need Kubernetes, you do not need a local cluster (kind/minikube), you do not need Helm to run three containers on your laptop. Reaching for those is the same over-engineering the CHOOSE TARGET ladder warns against, just at dev scale.

Compose has stopped being enough when: you need to replicate real orchestration behavior locally (service mesh, complex networking, multi-node scheduling) because prod genuinely runs Kubernetes — and even then, only the team operating that cluster needs the local parity. For everyone else, compose is the ceiling, and that's a feature.

## Quick checklist

- App + every backing service (DB, cache, queue, worker) in one file, one `up`.
- `depends_on` uses `condition: service_healthy`; every stateful service has a healthcheck.
- Named volumes for data that should survive restarts.
- Services talk by service name, not `localhost`.
- `.env.example` committed; real `.env.local` git-ignored; zero prod secrets anywhere.
- Image versions pinned to match prod majors.
- App builds from the shipping Dockerfile, not a bespoke dev image.
