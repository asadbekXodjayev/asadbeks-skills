import { setupServer } from 'msw/node'
import { handlers } from './handlers'

/** Shared MSW node server — started/reset/closed in src/test/setup.ts. */
export const server = setupServer(...handlers)
