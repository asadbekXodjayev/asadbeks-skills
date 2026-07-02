import { chromium } from 'playwright'
import { mkdirSync, writeFileSync } from 'fs'

const BASE = 'http://localhost:3000'
const dir = `C:/Users/hp/Desktop/cargolink-app/qa/runs/focused`
mkdirSync(`${dir}/shots`, { recursive: true })

const browser = await chromium.launch()
const out = { A_whatsapp: {}, B_otpClear: {} }
const alertText = (page) => page.locator('[role="alert"]').first().textContent({ timeout: 1500 }).catch(() => null)

/* ── Scenario A: WhatsApp (default channel) → expect 503 surfaced ── */
{
  const page = await browser.newPage()
  const net = []
  page.on('response', r => { if (r.url().includes('/auth/send-otp')) net.push({ status: r.status(), url: r.url() }) })
  await page.goto(`${BASE}/auth`, { waitUntil: 'networkidle' })
  await page.locator('#auth-phone').fill('901234567')
  await page.getByRole('button', { name: 'WhatsApp' }).click()           // ensure WhatsApp channel
  const resp = page.waitForResponse(r => r.url().includes('/auth/send-otp'), { timeout: 10000 }).catch(() => null)
  await page.getByRole('button', { name: 'Get code' }).click()
  const r = await resp
  await page.waitForTimeout(1200)
  out.A_whatsapp = {
    sendOtpStatus: r ? r.status() : 'NO_REQUEST',
    errorShown: await alertText(page),
    reachedOtp: (await page.locator('input[autocomplete="one-time-code"]').count()) > 0,
    net,
  }
  await page.screenshot({ path: `${dir}/shots/A-whatsapp-default.png`, fullPage: true })
  await page.close()
}

/* ── Scenario B: Telegram → OTP → wrong code → do inputs clear? (spec says must NOT) ── */
{
  const page = await browser.newPage()
  const net = []
  page.on('response', r => { if (r.url().includes('/auth/')) net.push({ status: r.status(), url: r.url().split('/api/v1')[1] }) })
  await page.goto(`${BASE}/auth`, { waitUntil: 'networkidle' })
  await page.locator('#auth-phone').fill('901234567')
  await page.getByRole('button', { name: 'Telegram' }).click()
  const sendResp = page.waitForResponse(r => r.url().includes('/auth/send-otp'), { timeout: 10000 }).catch(() => null)
  await page.getByRole('button', { name: 'Get code' }).click()
  await sendResp
  await page.waitForSelector('input[autocomplete="one-time-code"]', { timeout: 8000 })
  await page.waitForTimeout(400)
  const otp = page.locator('input[autocomplete="one-time-code"]')
  out.B_otpClear.autofocusFirstInput = await page.evaluate(() =>
    document.activeElement === document.querySelectorAll('input[autocomplete="one-time-code"]')[0])
  for (let i = 0; i < 6; i++) await otp.nth(i).fill(String(i + 1))   // 123456 (wrong)
  await page.waitForTimeout(200)
  out.B_otpClear.before = await page.evaluate(() =>
    [...document.querySelectorAll('input[autocomplete="one-time-code"]')].map(i => i.value).join(''))
  await page.screenshot({ path: `${dir}/shots/B-otp-filled.png`, fullPage: true })
  const verResp = page.waitForResponse(r => r.url().includes('/auth/verify-otp'), { timeout: 10000 }).catch(() => null)
  await page.getByRole('button', { name: 'Confirm' }).click()
  const vr = await verResp
  await page.waitForTimeout(1200)
  out.B_otpClear.verifyStatus = vr ? vr.status() : 'NO_REQUEST'
  out.B_otpClear.errorShown = await alertText(page)
  out.B_otpClear.after = await page.evaluate(() =>
    [...document.querySelectorAll('input[autocomplete="one-time-code"]')].map(i => i.value).join(''))
  out.B_otpClear.net = net
  await page.screenshot({ path: `${dir}/shots/B-otp-after-wrong.png`, fullPage: true })
  await page.close()
}

await browser.close()
writeFileSync(`${dir}/result.json`, JSON.stringify(out, null, 2))
console.log(JSON.stringify(out, null, 2))
