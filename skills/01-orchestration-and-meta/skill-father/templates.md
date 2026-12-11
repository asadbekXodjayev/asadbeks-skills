# Templates

Contents: 1 Strict · 2 Guided · 3 Open · 4 Umbrella · 5 Linked file

## 1. Strict (reports, prices, deletes, read-only rules)
```
---
name: <topic>
description: <What it produces>. Use when <exact situations and words>.
---
# <Title>
Mode: strict. Follow the steps in order; do not improvise.
## Never
- <rule with the concrete failure it prevents>
## Steps
- [ ] 1. <action with exact tool/command>
- [ ] 2. ...
## Output template
<exact layout, with placeholders>
## Verify
<commands or checks, and what a pass looks like>
```

## 2. Guided
```
# <Title>
Mode: guided. Default path below; deviate only for the listed cases.
| Need | Go to |
## Default path
1. <step> (why: <reason>)
## Exceptions
- <case> -> <what changes>
```

## 3. Open (review, research, brainstorm)
```
# <Title>
Mode: open within barriers.
## First ask
Scope: <ladder from small to whole>. If unclear, pick the smallest that answers the request and say so.
## Look at
<4-8 angles, one line each>
## Barriers
- Output at most <N> findings, ranked.
- Every finding: location, evidence, impact.
- End with "Not checked:" listing what was skipped.
```

## 4. Umbrella (many neighbours folded into one)
```
---
name: <domain>
description: <Domain> work: <list of sub-areas>. Use when <triggers from all merged skills>.
---
# <Domain>
## Pick one
| You are doing | Open | Mode |
|---|---|---|
| <task A> | `a-notes.md` | strict |
| <task B> | `b-notes.md` | guided |
## Shared rules (only what is true for every sub-area, under 30 lines)
```
Each linked file is the old skill, trimmed to its own contents line + body. The umbrella body never repeats them.

## 5. Linked file
```
# <Name>
Contents: <section> · <section> · <section>
<body>
```
