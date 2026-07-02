import { type ReactElement } from 'react'
import { render, type RenderOptions } from '@testing-library/react'
import userEvent from '@testing-library/user-event'

/** Render a component with a pre-configured userEvent instance. */
export function renderWithUser(ui: ReactElement, options?: RenderOptions) {
  return { user: userEvent.setup(), ...render(ui, options) }
}

export * from '@testing-library/react'
export { default as userEvent } from '@testing-library/user-event'
