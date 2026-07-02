import { defineConfig } from 'vitest/config'
import { resolve } from 'node:path'

export default defineConfig({
  test: {
    environment: 'happy-dom',
    include: ['src/**/*.{test,spec}.{ts,tsx}'],
    setupFiles: ['src/test/setup.ts'],
    // A stable, non-empty API origin so your HTTP layer builds absolute URLs that
    // MSW (node) can intercept. Rename to match your env var (VITE_/NEXT_PUBLIC_).
    env: { NEXT_PUBLIC_API_URL: 'https://api.test' },
    coverage: {
      provider: 'v8',
      reporter: ['text', 'html', 'lcov'],
      // Scope the gate to your critical logic, not presentational code.
      include: ['src/lib/**/*.{ts,tsx}'],
      exclude: ['src/lib/data/**', 'src/**/*.test.{ts,tsx}', 'src/test/**'],
      // Set just below current actuals once you measure them.
      thresholds: { lines: 80, functions: 70, branches: 80, statements: 80 },
    },
  },
  resolve: {
    alias: { '@': resolve(__dirname, 'src') },
  },
})
