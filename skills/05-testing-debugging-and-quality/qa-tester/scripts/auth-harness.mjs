import { chromium } from 'playwright'
import { mkdirSync, writeFileSync } from 'fs'

const BASE = 'http://localhost:3000'
const ts = new Date().toISOString().replace(/[:.]/g, '-')
const dir = `C:/Users/hp/Desktop/cargolink-app/qa/runs/${ts}`
mkdirSync(`${dir}/shots`, { recursive: true })

const console_log = []
const network = []
const pageerrors = []
const notes = {}

const browser = await chromium.launch()
const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } })
const page = await ctx.newPage()

page.on('console', m => { if (['error', 'warning'].includes(m.type())) console_log.push({ type: m.type(), text: m.text() }) })
page.on('pageerror', e => pageerrors.push({ message: e.message }))
page.on('response', async r => {
  const u = r.url()
  if (u.includes('/api/v1/') || u.includes('fan.sarbon.me')) {
    network.push({ status: r.status(), method: r.request().method(), url: u })
  }
})

const shot = (n) => page.screenshot({ path: `${dir}/shots/${n}.png`, fullPage: true })
const txt = async () => (await page.locator('[role="alert"]').first().textContent().catch(() => null))

try {
  // 1. /auth desktop render
  await page.goto(`${BASE}/auth`, { waitUntil: 'networkidle' })
  await page.waitForTimeout(800)
  await shot('01-auth-desktop')
  notes.h1 = await page.locator('h1').first().textContent().catch(() => null)

  // 2. country selector open + search
  await page.getByRole('button', { name: /\+998/ }).first().click().catch(() => {})
  await page.waitForTimeout(300)
  await shot('02-country-open')
  const searchBox = page.locator('input[placeholder="Search country / code"]')
  if (await searchBox.count()) { await searchBox.fill('china'); await page.waitForTimeout(300); await shot('03-country-search-china') }
  await page.keyboard.press('Escape').catch(() => {})

  // 3. validation: empty phone -> Get Code
  const getCode = page.getByRole('button', { name: /код|code|Получить|Olish/i }).first()
  await getCode.click().catch(() => {})
  await page.waitForTimeout(400)
  notes.emptyPhoneError = await txt()
  await shot('04-empty-phone-error')

  // 4. valid phone + DEFAULT channel (whatsapp) -> expect 503 shown
  const phoneInput = page.locator('#auth-phone')
  await phoneInput.fill('901234567')
  await page.waitForTimeout(200)
  await getCode.click()
  await page.waitForTimeout(2500)
  notes.whatsappError = await txt()
  notes.urlAfterWhatsapp = page.url()
  await shot('05-whatsapp-503')

  // 5. switch to Telegram -> Get Code -> expect OTP screen
  const tg = page.getByRole('button', { name: /telegram/i }).first()
  if (await tg.count()) { await tg.click(); await page.waitForTimeout(200) }
  await getCode.click().catch(() => {})
  await page.waitForTimeout(2800)
  notes.urlAfterTelegram = page.url()
  notes.otpReached = (await page.locator('input[autocomplete="one-time-code"]').count()) > 0
  await shot('06-otp-screen')

  // 6. OTP autofocus + wrong code -> verify -> does it clear? (spec contradiction)
  notes.otpAutofocused = await page.evaluate(() => document.activeElement?.getAttribute('autocomplete') === 'one-time-code')
  const otpInputs = page.locator('input[autocomplete="one-time-code"]')
  const n = await otpInputs.count()
  if (n >= 6) {
    for (let i = 0; i < 6; i++) { await otpInputs.nth(i).fill(String((i + 1) % 10)) }
    await page.waitForTimeout(300)
    await shot('07-otp-filled')
    notes.otpBeforeVerify = await page.evaluate(() =>
      [...document.querySelectorAll('input[autocomplete="one-time-code"]')].map(i => i.value).join(''))
    const verify = page.getByRole('button', { name: /Подтвердить|Verify|Tasdiq|Войти|Sign/i }).first()
    await verify.click().catch(() => {})
    await page.waitForTimeout(2500)
    notes.otpError = await txt()
    notes.otpAfterVerify = await page.evaluate(() =>
      [...document.querySelectorAll('input[autocomplete="one-time-code"]')].map(i => i.value).join(''))
    await shot('08-otp-after-wrong-code')
  }

  // 7. mobile render of /auth
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto(`${BASE}/auth`, { waitUntil: 'networkidle' })
  await page.waitForTimeout(600)
  await shot('09-auth-mobile')

  // 8. protected route guard: /profile unauthenticated -> /auth
  await page.setViewportSize({ width: 1440, height: 900 })
  await page.goto(`${BASE}/profile`, { waitUntil: 'networkidle' })
  await page.waitForTimeout(1500)
  notes.profileRedirectUrl = page.url()
  await shot('10-profile-guard')

} catch (e) {
  notes.fatal = String(e)
} finally {
  writeFileSync(`${dir}/console.json`, JSON.stringify(console_log, null, 2))
  writeFileSync(`${dir}/network.json`, JSON.stringify(network, null, 2))
  writeFileSync(`${dir}/pageerrors.json`, JSON.stringify(pageerrors, null, 2))
  writeFileSync(`${dir}/notes.json`, JSON.stringify(notes, null, 2))
  await browser.close()
  console.log('RUN_DIR=' + dir)
  console.log(JSON.stringify({ notes, console_errors: console_log.length, pageerrors: pageerrors.length }, null, 2))
}
