# Idea Loop — Prompt Templates

Contents: Universal template · Landing Page · Three.js/Animation App · SaaS/Web App · Mobile App (Flutter) · Complex Multi-Feature App · Controlling Loop Depth · Stopping Mid-Loop · Reading Loop Progress

Copy any of these into Claude Code to run the idea-loop skill.

---

## Universal (works for any idea)

```
/idea-loop "[your seed here]"
```

Or without the command:
```
Run the full idea-loop on this: [your seed]
Take this all the way from idea to complete app: [your seed]
Loop this until done: [your seed]
```

---

## Template: Landing Page

```
/idea-loop "landing page for [topic/product]"
```

Example:
```
/idea-loop "landing page about birds — focus on bird photography community"
```

What the loop will produce:
- Full multi-section landing page (HTML/CSS/JS)
- Responsive mobile layout
- Animations / scroll reveals
- Technical specification .docx
- QA report

---

## Template: Three.js / Animation App

```
/idea-loop "Three.js [description] with [animation style] and [interaction type]"
```

Example:
```
/idea-loop "Three.js portfolio site with scroll-triggered section reveals, each section shows a different geometric sculpture, parallax depth, smooth camera transitions between sections"
```

What the loop will produce:
- Full Three.js scene setup
- GSAP + ScrollTrigger integration
- All geometric objects and materials
- Camera animation system
- Mobile fallback
- Performance-optimised (target 60fps)
- Technical specification .docx
- QA report

---

## Template: SaaS / Web App

```
/idea-loop "[app type] for [target user] that does [core mechanic]"
```

Example:
```
/idea-loop "freight tracking dashboard for logistics managers — shows live order status, driver location on map, and daily P&L summary"
```

What the loop will produce:
- Full React/Next.js app (or stack inferred from context)
- All screens in scope
- Data model
- API design (if backend needed)
- Technical specification .docx
- QA report

---

## Template: Mobile App (Flutter)

```
/idea-loop "Flutter mobile app for [user] that [core mechanic]"
```

Example:
```
/idea-loop "Flutter driver app for truck drivers — shows assigned orders, route on map, status update buttons, call dispatcher button"
```

---

## Template: Complex Multi-Feature App

```
/idea-loop "[full description with tech requirements, user types, and features]"
```

Example:
```
/idea-loop "
A Central Asia freight marketplace called Sarbon.
Users: dispatchers (web), truck drivers (mobile), cargo owners (web).
Core: dispatcher posts loads → drivers bid → dispatcher accepts → both track order live.
Tech: Go/Gin backend, PostgreSQL, React web app, Flutter mobile app.
MVP scope: order CRUD, bidding flow, status updates, basic map view.
"
```

---

## Controlling Loop Depth

Add these flags to the seed to tune the loop:

```
"[seed]" — quick version, stop after MVP
"[seed]" — full version, include v-next features
"[seed]" — spec only, don't build yet
"[seed]" — skip brainstorm, I know what I want
```

---

## Stopping Mid-Loop

At any point, you can:
- **Pause**: tell Claude Code "pause the loop" — it will finish the current phase and wait
- **Redirect**: tell Claude Code "change direction to [X]" — it will loop back to BRAINSTORM/THINK with the new direction
- **Skip ahead**: tell Claude Code "skip to BUILD, use the current spec" — it will advance
- **Stop**: tell Claude Code "stop the loop, give me what you have" — delivers current state + summary

---

## Reading Loop Progress

The loop reports at the end of each phase:

```
[PHASE N COMPLETE: BRAINSTORM]
→ Direction selected: [X]
→ Gate: ✅ passed / ❌ re-running (attempt N)
→ Advancing to: THINK
```

And when done:
```
✅ LOOP COMPLETE
────────────────
Built: [what]
Phases: 7 of 7
Iterations: [N total loop-backs]
Spec: [filename]
QA: all AC passed
v-next: [top ideas deferred]
```
