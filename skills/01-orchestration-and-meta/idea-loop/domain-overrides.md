# Domain Overrides

Contents: Landing Pages/Marketing · Three.js/WebGL/3D · Mobile (Flutter) · Go/Gin Backend APIs · React/Next.js Web Apps · Dashboards/Data Apps · Complex Multi-Domain Apps

When the loop detects a specific domain from the seed, these overrides apply on top of the default phase flow.

---

## 🌐 Landing Pages / Marketing Sites

**Detected by:** "landing page", "promo site", "marketing site", "hero", "conversion"

**Skills activated:**
- `frontend` — layout, component patterns, responsive design
- `frontend-design` — typography, color direction, visual hierarchy (distinctive, no AI-slop)
- `frontend` — scroll reveals, section transitions
- `generate-image` — real hero/section imagery (never placeholder boxes)
- `a11y-audit` — accessibility pass before QA

**Build constraints:**
- Mobile-first. Design and test at 375px first.
- Performance: no unoptimized images, no render-blocking scripts
- Hero must load in ≤2s on 4G
- Every section must have a clear CTA or value statement

**Mandatory sections to consider (pick relevant):**
- Hero (headline, sub, CTA, visual)
- Problem/value (why this matters)
- Features/benefits (what it does)
- Social proof (testimonials, logos, stats)
- FAQ
- Final CTA / footer

**Animation approach:**
- Intersection Observer for scroll reveals
- CSS transitions preferred over JS for simple animations
- GSAP only if complex sequenced animations needed

---

## 🎲 Three.js / WebGL / 3D Apps

**Detected by:** "three.js", "threejs", "webgl", "3d", "animation", "scroll transitions", "parallax 3d"

**Skills activated:**
- `threejs` — MUST read SKILL.md before any 3D code
- `frontend` — 2D overlay UI elements
- `frontend-design` — color palette, typography for 2D elements
- `performance-optimization` — hold the 60fps target

**Build constraints:**
- Always read `/mnt/skills/user/threejs/SKILL.md` before writing any scene code
- Use GSAP + ScrollTrigger for scroll-driven animation (not custom scroll listeners)
- OrbitControls when user camera interaction is needed
- Draco compression for any imported .glb/.gltf models
- 60fps target — profile on first render, flag if not achieved
- Fallback message for devices without WebGL support

**Scene checklist:**
- [ ] Scene, camera, renderer initialised correctly
- [ ] Resize handler (window resize → update camera aspect + renderer size)
- [ ] Animation loop with requestAnimationFrame
- [ ] Dispose on unmount (prevent memory leaks)
- [ ] Lighting: at minimum ambient + directional

**Common patterns:**
- Scroll-driven: sections mapped to ScrollTrigger timelines, camera moves between points
- Portfolio: each section = different object/scene, smooth transition
- Product viz: OrbitControls, environment map, material showcase
- Interactive: raycasting for hover/click on objects

---

## 📱 Mobile Apps (Flutter)

**Detected by:** "flutter", "mobile app", "iOS app", "Android app", "driver app"

**Skills activated:**
- `flutter` — Flutter/Dart implementation patterns
- `flutter-tester` — widget + integration tests
- `swiftui-pro` — if the target is native iOS/macOS instead of Flutter
- `frontend` — mobile UX patterns, navigation, component design
- `sys-design` + `backend` (`api-design.md`) — if backend API needed

**Build constraints:**
- Use Flutter null safety throughout
- State management: Provider for simple, Riverpod for complex
- Navigation: GoRouter preferred
- Maps: google_maps_flutter for maps, if truck routing → OpenStreetMap/OSRM (free)
- Firebase: check minimum iOS version compatibility before adding any Firebase package
- Design to Material 3 unless brief specifies otherwise

---

## ⚙️ Go/Gin Backend APIs

**Detected by:** "go", "golang", "gin", "backend", "API", "REST API"

**Skills activated:**
- `sys-design` — service boundaries, architecture graphs
- `backend` (`api-design.md`) — route + request/response contracts
- `documentation-and-adrs` — tech decisions (DB, auth, caching) recorded as ADRs
- `backend` (`database.md`) — PostgreSQL schema, migrations, indexes
- `security-and-hardening` + `env-secrets-manager` — auth, secrets, input validation

**Build constraints:**
- Gin for HTTP layer
- PostgreSQL with pgx driver
- Migrations via golang-migrate
- JWT for auth (no sessions)
- Structured logging (zerolog or zap)
- Graceful shutdown
- Docker-ready: Dockerfile + docker-compose.yml for local dev

**API design order:**
1. Define data model (PostgreSQL schema)
2. Define API contract (routes, request/response shapes)
3. Write migrations
4. Implement handlers
5. Write tests

---

## ⚛️ React / Next.js Web Apps

**Detected by:** "react", "next.js", "nextjs", "web app", "dashboard", "SaaS"

**Skills activated:**
- `frontend` — component patterns, layout, dark mode
- `frontend-design` — typography, color system
- `frontend` — micro-interactions, transitions
- `frontend` — client global state
- `frontend` — typed HTTP layer + TanStack Query
- `backend` (api-design.md, database.md) — if full-stack
- `backend` (`payments-stripe.md`) — if SaaS has billing

**Build constraints:**
- TypeScript always
- Next.js App Router preferred (not Pages Router)
- Tailwind CSS for styling
- shadcn/ui for component library
- Tanstack Query for data fetching
- Zod for form validation

---

## 📊 Dashboards / Data Apps

**Detected by:** "dashboard", "analytics", "P&L", "reporting", "KPI"

**Skills activated:**
- `frontend` — dashboard layout, KPI card patterns
- `infographics` — chart/visual composition for web dashboards
- `scientific-visualization` / `matplotlib` / `seaborn` — if Python charts needed
- `statistical-analysis` — if the data needs real aggregation/stats first

**Build constraints:**
- KPI cards at the top (most important numbers first)
- Charts below KPIs
- Filters/date range above charts
- Tables at the bottom (detail level)
- Mobile: stack all columns vertically

---

## 📝 Complex Multi-Domain Apps

**Detected by:** Multiple user types named, multiple tech layers named, large scope

**Approach:**
1. Run full BRAINSTORM to scope down to MVP
2. In PHASE PLAN, split into backend / frontend / mobile tracks
3. BUILD in this order: data model → API → web UI → mobile UI → integrations
4. Use `decider` at the start of each track to pick the right skills
5. For independent tracks, use `dispatching-parallel-agents` + `using-git-worktrees` to build them concurrently without collisions

**Parallel tracks (via `using-git-worktrees`):**
```
Track A: Backend (Go/Gin + PostgreSQL)
Track B: Web frontend (React/Next.js)
Track C: Mobile (Flutter)
```

Otherwise: sequential, backend first (API contract enables frontend/mobile).
