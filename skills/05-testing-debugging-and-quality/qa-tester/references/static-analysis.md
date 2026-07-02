# Static Analysis Checklist (Step 2)

Read the source files of every in-scope feature. Work category by category. For each finding, record: file:line, category, what could go wrong, and how to confirm it at runtime (this feeds the Step-3 interaction script).

Useful grep starting points are listed per category — grep narrows the search, but always read the surrounding code before logging a finding.

## 1. Error handling & runtime errors

- Promises without `.catch()` / `await` without try/catch on operations that can fail (fetch, IO, parsing)
  - grep: `await fetch`, `\.then\(` without nearby `catch`
- Empty catch blocks or `catch (e) {}` — errors silently swallowed
- `JSON.parse` on untrusted/network data without try/catch
- Accessing nested properties without optional chaining where data comes from the network (`data.user.name` → crash on null)
- Array index access without bounds check after `.find()` / filter that may return nothing
- Event handlers that can throw (no guard on null refs, e.g. `ref.current.focus()`)
- `setTimeout`/`setInterval` not cleared on unmount → state updates on unmounted components
- Type coercion traps: `==` vs `===`, falsy checks that break on `0`/`""`

## 2. Network layer

- No handling of non-2xx responses (`fetch` does NOT throw on 4xx/5xx — grep `fetch(` and check for `res.ok` / status checks)
- No timeout/AbortController — requests can hang forever
- Race conditions: rapid navigation or repeated clicks firing overlapping requests; latest response not guaranteed to win (look for missing request cancellation or sequence guards)
- Response shape assumed: code destructures fields without validating the payload
- Retries on non-idempotent requests (POST retried blindly → duplicates)
- Pagination/infinite scroll: off-by-one, duplicate pages, no end-of-list handling
- Hardcoded API URLs / ports / localhost left in code
- Auth token expiry: no 401 handling → user stuck on dead screens
- WebSocket: no reconnect logic, no handling for messages arriving before init completes

## 3. State & UI logic

- Missing **loading** state (UI shows stale/blank data during fetch)
- Missing **empty** state (what renders with 0 items?)
- Missing **error** state (failed fetch → blank screen?)
- Double-submit: submit buttons not disabled while a request is in flight
- Stale closure bugs in hooks (deps arrays missing values)
- State derived from props copied into local state and never synced
- Optimistic updates without rollback on failure
- List rendering without stable keys (index-as-key on reorderable lists)

## 4. Layout & visual risks (visible in code before running)

- Hardcoded pixel widths/heights on containers holding dynamic text
- Long-string overflow: usernames, emails, company names, addresses with no truncation/wrap strategy — especially risky with Russian/Uzbek/German-length translations
- `position: fixed`/`absolute` elements that can cover content on small screens
- z-index arms race (grep `z-index` / `z-[0-9]`, look for conflicting stacks: modals vs dropdowns vs toasts)
- Images without width/height or aspect-ratio → layout shift
- `overflow: hidden` clipping focus rings or dropdowns
- Media-query gaps: breakpoints that leave a dead zone (e.g., styles for <768 and >1024 but nothing between)
- `100vh` on mobile (browser chrome makes it overflow)

## 5. Forms & validation

- Client-side validation only on submit, none on blur/change (or vice versa, mismatched with UX expectations)
- No max-length where the backend has one → server 400 surprises the user
- Number inputs accepting negative/zero where invalid (prices, quantities, weights)
- Phone/email regexes that reject valid international formats (+998 …)
- Validation errors not tied to fields (one generic toast for 5 broken fields)
- Form state not reset/preserved correctly after failed submit
- File uploads: no type/size validation, no progress, no error path

## 6. i18n & localization

- Hardcoded user-facing strings outside the translation system (grep for quoted Cyrillic/Latin UI strings in components)
- Translation keys used but missing from one or more locale files (cross-check the JSON/ARB files)
- String concatenation that breaks word order in other languages
- Dates/numbers/currency not formatted per locale (`toLocaleString`, `Intl.*` absent)
- Pluralization done with naive `count + " items"` logic

## 7. Security smells

- API keys, tokens, secrets committed in client code or .env files in the repo
- `dangerouslySetInnerHTML` / `innerHTML` / `v-html` with any user-influenced data
- Routes/components missing the auth guard others have (compare route configs)
- Sensitive data logged to console
- IDs in URLs with no server-side ownership check evident in API code (flag for backend review)

## 8. Accessibility

- Images without alt, inputs without labels, buttons that are `<div onClick>`
- Keyboard traps in modals; modals without focus management or Escape-to-close
- Color used as the only signal (red border = error, with no text)
- Disabled-looking interactive elements with no `disabled` attribute

## 9. Performance red flags (report as Medium/Low)

- Unthrottled scroll/resize/input handlers doing heavy work
- Large lists rendered without virtualization (hundreds of rows)
- Re-fetch on every render (fetch in render body / missing memoization)
- Bundles importing entire libraries for one function

## Output of this step

A `potential-bugs` list. Each entry: `{file, line, category, description, runtime_check}` where `runtime_check` is the concrete action to confirm it in Step 3 (e.g., "submit the order form twice rapidly", "load /drivers with the API returning 500"). Feed these checks into the qa-run.json interactions.
