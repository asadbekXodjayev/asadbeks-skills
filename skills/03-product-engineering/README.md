# 03 — Product Engineering

Building the actual product surface — backend logic, frontend UI, AI-in-product integration, and mobile. Includes two multi-skill sub-collections (`dart/`, `flutter/`) with 11 and 10 focused Dart/Flutter skills respectively.

| Skill | Description |
|---|---|
| [`backend-engineering`](backend-engineering/SKILL.md) | Builds the server side — endpoints, handlers, mutations, queues/cron/webhooks, idempotency. Owns the implementation behind a contract (not the contract itself — routes to `api-and-interface-design`, `database-schema-designer`, `api-communication`, `auth-and-authorization`). |
| [`frontend-ui-engineering`](frontend-ui-engineering/SKILL.md) | Builds production-quality, non-AI-generated-looking UIs — components, layouts, state. |
| [`api-communication`](api-communication/SKILL.md) | Talking to a backend from a web app: a single typed HTTP layer, TanStack Query for server state, auth-token injection with refresh-queue, consistent error/loading/empty states. Works with axios or fetch. |
| [`auth-and-authorization`](auth-and-authorization/SKILL.md) | Identity, sign-in, sessions, tokens, and who-can-do-what — login, RBAC/ABAC, SSO/SAML/SCIM, passkeys/MFA, JWTs, password reset. Never hand-rolls crypto/session primitives; enforces authorization server-side. |
| [`ai-app-engineering`](ai-app-engineering/SKILL.md) | Wires an LLM feature into a web product (the integration layer, not ML research) — Vercel AI SDK, streaming UIs, structured output, tool-calling, RAG-at-integration-level, prompt-injection/cost/eval guardrails. |
| [`mcp-server-builder`](mcp-server-builder/SKILL.md) | Designs and ships production-ready MCP servers from OpenAPI contracts — Python/TypeScript, schema validation, safe evolution. |
| [`zustand`](zustand/SKILL.md) | Zustand (v5) state management best practices — store creation, TS typing, selectors, middleware (persist/devtools/immer), slices, SSR/Next.js per-request stores. |
| [`framer-motion`](framer-motion/SKILL.md) | Framer Motion / Motion for React best practices — variants, `AnimatePresence`, layout animations, gestures, performance, reduced-motion accessibility. |
| [`localization`](localization/SKILL.md) | i18n/localization best practices (i18next/react-i18next) — translation keys, locale files, language switching, number/date/currency formatting. |
| [`stripe-integration-expert`](stripe-integration-expert/SKILL.md) | Production-grade Stripe integrations — subscriptions/trials/proration, one-time payments, usage billing, checkout sessions, idempotent webhooks, customer portal. Next.js/Express/Django patterns. |
| [`threejs`](threejs/SKILL.md) | Master-level guidance for Three.js/WebGL/WebGPU — physics, shaders (GLSL/TSL), post-processing, glTF loading/optimization, animation, R3F vs vanilla, performance profiling. |
| [`swiftui-pro`](swiftui-pro/SKILL.md) | SwiftUI development for iOS/macOS UI. |
| [`flutter`](flutter/) | 10 sub-skills for Flutter app development: integration/widget tests, widget previews, architecture best practices, responsive layouts, layout-issue fixes, JSON serialization, declarative routing, localization setup, and the `http` package. |
| [`flutter-tester`](flutter-tester/SKILL.md) | Flutter widget and integration test authoring/execution. |
| [`dart`](dart/) | 11 sub-skills for Dart: CLI app structure, unit tests, coverage collection, runtime-error fixing, test-mock generation, migrating to `package:checks`, package-conflict resolution, static analysis, FFI asset setup, `ffigen` usage, and pattern matching. |
