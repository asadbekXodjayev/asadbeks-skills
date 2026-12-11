# Stripe billing

Contents: 1 Verify first · 2 Lifecycle states · 3 Setup and checkout · 4 Plan changes · 5 Webhook handler · 6 Usage billing · 7 Gating · 8 Local testing · 9 Pitfalls

## 1. Verify first
Stripe's API changes. Before writing code, check the current Stripe docs for the API version, Checkout, Billing Meters vs legacy usage records, and `retrieveUpcoming` replacements. Pin `apiVersion` explicitly. Billing is money: SECURE gate and a test for every webhook path are mandatory (`webhooks-and-integration.md` for general mechanics).

## 2. Lifecycle states
`trialing | active | past_due | canceled | cancel_pending | paused | unpaid`.
Trial -> paid -> active -> cancel (pending until period end -> canceled) -> reactivate. Downgrade applies at period end. Trial ending without payment -> past_due; repeated failures -> canceled.

## 3. Setup and checkout
- One `stripe` client from `STRIPE_SECRET_KEY`, pinned `apiVersion`; price ids in env, mapped by plan and interval.
- Checkout route: authenticate, get or create the Stripe customer and store `stripeCustomerId`, create a session with `mode: "subscription"`, `customer`, `line_items`, `allow_promotion_codes`, `subscription_data.trial_period_days` only if the user has not had a trial, and `metadata.userId` on both session and subscription. Without `userId` metadata you cannot link a subscription to a user.

## 4. Plan changes
Upgrade now: `subscriptions.update` with `proration_behavior: "always_invoice"`. Downgrade at period end: `proration_behavior: "none"`. Always preview proration (upcoming invoice) and show the amount before confirming.

## 5. Webhook handler (idempotent)
1. Read the raw body (`req.text()`), verify with `stripe.webhooks.constructEvent(body, signature, STRIPE_WEBHOOK_SECRET)`; 400 on failure.
2. Dedupe on `event.id` in a `stripe_events` table; skip if seen.
3. Handle: `checkout.session.completed` (link user, store customer, subscription, price, period end, `hasHadTrial`), `customer.subscription.created|updated|deleted`, `invoice.payment_succeeded` (status active, period end), `invoice.payment_failed` (past_due, dunning by `attempt_count`).
4. Mark the event processed only after success. On error return 500 so Stripe retries.
5. Events can arrive out of order: re-fetch the object from the Stripe API before writing to the database; do not trust the event payload alone.
6. Look up users by subscription id with a fallback to customer id; throw if neither is found.
Slow work goes to a job; ack fast.

## 6. Usage billing
Report metered usage per subscription item with an idempotency key. Check whether your account uses legacy usage records or Billing Meters (section 1) before choosing the call.

## 7. Gating
Active if status is `active` or `trialing`; `past_due` counts as active only until `stripeCurrentPeriodEnd` (grace period). Gate server-side with a `requireActiveSubscription()` helper that redirects to billing.

## 8. Local testing
`stripe login`, `stripe listen --forward-to localhost:3000/api/webhooks/stripe`, `stripe trigger checkout.session.completed | customer.subscription.updated | invoice.payment_failed`. Test cards: success `4242 4242 4242 4242`, 3D Secure `4000 0025 0000 3155`, decline `4000 0000 0000 0002`, insufficient funds `4000 0000 0000 9995`.

## 9. Pitfalls
Double-processing on retry (idempotency table) · trusting event data (re-fetch) · trial abuse (store `hasHadTrial`) · proration surprises (preview) · customer portal features must be enabled in the Stripe dashboard (Billing -> Customer portal) · missing `userId` metadata.
