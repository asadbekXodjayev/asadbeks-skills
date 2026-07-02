import { http, HttpResponse } from 'msw'

// Match the API origin your HTTP layer uses in tests (vitest.config.ts env).
const API = 'https://api.test/api/v1'

/** Adapt to your envelope; this assumes { success, data }. */
function ok(data) {
  return HttpResponse.json({ success: true, data })
}

// Add one handler per endpoint your component/integration tests touch.
export const handlers = [
  http.get(API + '/health', () => ok({ ok: true })),
  // http.post(API + '/auth/login', () => ok({ token: 'test' })),
]
