import { type Page } from '@playwright/test'

/** Shared base for all page objects. */
export abstract class BasePage {
  constructor(protected readonly page: Page) {}

  async navigate(path: string): Promise<void> {
    await this.page.goto(path)
  }

  async waitForReady(): Promise<void> {
    await this.page.waitForLoadState('networkidle')
  }
}
