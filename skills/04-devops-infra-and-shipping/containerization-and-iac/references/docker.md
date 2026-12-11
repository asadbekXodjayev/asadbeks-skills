# Docker — minimal, non-root, reproducible images

You are here only because CHOOSE TARGET confirmed a container is the right answer. A Dockerfile has one job: package the app into the **smallest, safest, most cache-friendly** image that runs. Every rule below serves that.

## The non-negotiables (every image, every language)

1. **Multi-stage build** — a fat build stage, a thin runtime stage. Never ship compilers, dev deps, or source you don't run.
2. **Pinned base** — `node:22-slim`, `python:3.12-slim`, distroless, or a digest. Never bare `:latest` (irreproducible, silently changes under you).
3. **Non-root `USER`** — create and switch to an unprivileged user before `CMD`. A container escape as root is a host compromise. This is not optional.
4. **`.dockerignore`** — exclude `node_modules`, `.git`, `.env*`, `.next/cache`, test output, local secrets. Keeps the build context (and any accidental secret leak) out of the image.
5. **Layer order for cache** — copy dependency manifests and install *before* copying source. Source changes every commit; deps don't. Getting this wrong means every build reinstalls everything.
6. **`HEALTHCHECK`** — so the orchestrator knows the process is actually serving, not just alive.
7. **Scan before ship** — Trivy / Grype / Docker Scout in CI with a severity gate (fail on HIGH/CRITICAL). An unscanned image is a supply-chain gamble.

---

## Next.js 15 — `output: 'standalone'` (the big win)

Set `output: 'standalone'` in `next.config.js`. Next then traces exactly the files needed and emits `.next/standalone` — you copy *that* plus `.next/static` and `public`, and skip the entire `node_modules` tree. This is the difference between a ~1 GB image and a ~150 MB one.

```dockerfile
# ---- deps ----
FROM node:22-slim AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

# ---- build ----
FROM node:22-slim AS build
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npm run build          # next.config.js has output: 'standalone'

# ---- runtime ----
FROM node:22-slim AS runner
WORKDIR /app
ENV NODE_ENV=production PORT=3000
RUN groupadd -r nodejs && useradd -r -g nodejs nextjs
COPY --from=build /app/public ./public
COPY --from=build --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=build --chown=nextjs:nodejs /app/.next/static ./.next/static
USER nextjs
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s CMD node -e "fetch('http://localhost:3000/api/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
CMD ["node", "server.js"]
```

Distroless variant for the runner: `FROM gcr.io/distroless/nodejs22-debian12` — no shell, no package manager, smaller attack surface. Trade-off: harder to debug (no shell to exec into); use slim while iterating, distroless once stable.

---

## Node (non-Next) services

Same shape: `npm ci` in a build stage, then either copy the pruned `node_modules` (`npm ci --omit=dev`) into a slim runtime, or bundle with `esbuild`/`tsup` to a single file and ship that on distroless. Bundling collapses the runtime to your code + a tiny base.

## Go — the smallest images there are

Go compiles to a static binary, so the runtime stage can be `scratch` or `distroless/static`:

```dockerfile
FROM golang:1.23 AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 GOOS=linux go build -ldflags="-s -w" -o /app ./cmd/server

FROM gcr.io/distroless/static-debian12
COPY --from=build /app /app
USER nonroot:nonroot
ENTRYPOINT ["/app"]
```

Result: single-digit-to-low-tens of MB. `CGO_ENABLED=0` is what makes the binary fully static so `scratch`/`static` works.

## Python — slim + a proper dependency layer

Use `python:3.12-slim`, install into a venv (or use `uv`), and copy the venv into the runtime stage. Order: copy `requirements.txt`/`pyproject.toml` and install *before* copying source. Distroless Python exists (`gcr.io/distroless/python3`) for a locked-down runtime. Avoid Alpine for Python — musl breaks many wheels and forces slow source builds; **the "alpine is smaller" instinct backfires for Python and often for Node too.** Prefer `-slim` (glibc) unless you've measured a real win.

---

## Alpine caveat

`node:alpine` looks tempting (small) but uses musl libc, which breaks native modules, changes DNS/threading behavior, and causes subtle prod-only bugs. Reach for `-slim` (Debian glibc) or distroless first. Only choose Alpine if you've verified your native deps work on musl and the size delta actually matters.

---

## Size & security checklist

- Multi-stage, runtime stage carries **only** the artifact + its runtime deps.
- Base pinned (tag or digest), `-slim`/distroless preferred over full.
- `.dockerignore` present and excludes secrets + `node_modules` + `.git`.
- Non-root `USER` set; no secrets baked into layers (they persist in history even if later deleted — use build secrets / runtime env).
- `HEALTHCHECK` defined; `EXPOSE` matches the app port.
- Deps installed before source copy (cache hits on code-only changes).
- Multi-arch when needed: `docker buildx build --platform linux/amd64,linux/arm64` (Apple Silicon dev → x86 prod is the classic footgun).
- Image scanned in CI; build fails on HIGH/CRITICAL (route findings to `security-audit` (`supply-chain.md`) + `security-audit` (`vuln-scanning.md`)).
- `docker history` shows no surprise fat layers; final size is in the expected range for the stack.
