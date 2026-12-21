---
id: knowledge.ux.mental-models
title: "Mental Models, Evidence-Based Personas (JTBD), and End-to-End User Journeys"
kind: knowledge
domain: ux
status: active
version: 0.1.0
aliases: [mental-models, knowledge.ux.mental-models--conceptual-model, personas, jtbd, user-journeys, journey-mapping, service-blueprint, knowledge.ux.personas, knowledge.ux.journeys]
covers: [knowledge.ux.mental-models, knowledge.ux.personas, knowledge.ux.journeys]
tags: [ux, mental-models, personas, journeys, discovery, research]
depends_on: [core.design-policy]
related: [knowledge.ux.information-architecture, knowledge.ux.nielsen]
sources: ["https://jnd.org/books/the-design-of-everyday-things-revised-and-expanded-edition/", "https://www.nngroup.com/articles/journey-mapping-101/", "https://www.nngroup.com/articles/persona/"]
updated: 2026-12-21
---

# Mental Models, Evidence-Based Personas (JTBD), and End-to-End User Journeys

## Problem, Applicability, and Counterexamples

Aligns software flows with how real users conceptualize their work, what jobs they are trying to complete, and where friction occurs across channels—preventing engineering-centric interfaces ("implementation model leaks") and fictional demographic personas nobody ever consults.

**When to use**: Product discovery, redesigning high-drop-off flows (onboarding, checkout, device pairing, multi-role approvals), scoping MVPs (`knowledge.product.discovery`, `knowledge.product.user-stories`), and aligning UX/engineering/product decisions.

**When to avoid / Counterexamples**:
- **Never fabricate stereotyped marketing personas** ("Sarah, 32, drinks oat lattes and likes yoga") without behavioral task data—demographic fluff produces zero actionable UI constraints!
- Do not spend 4 weeks painting a giant wall-sized journey poster when a 1-page Git-tracked task-flow friction table unblocks implementation today.

## Mechanism and Worked Example

### Mental Models vs. Implementation Models (Signifiers & Feedback)
Distinguished by Don Norman (*The Design of Everyday Things*) and Alan Cooper (*About Face*):
- **Implementation Model**: How the code/database actually works internally (PostgreSQL foreign keys, OAuth PKCE token exchanges, MQTT topics, SysEx hex buffers).
- **User Mental Model**: How the user expects the product to work based on prior real-world and software experience ("Save preset to bank 4", "Share document with Anna as Viewer").
- **Conceptual Model (Your UI Design)**: The deliberate bridge presented through labels, **signifiers** (clear cues showing *where* and *how* to act), **constraints**, and **immediate system feedback**.
- **Rule of thumb**: The closer your UI's conceptual model matches the user's mental model, the less training, documentation, and error recovery is required! When the real system MUST behave differently from naïve user expectations (e.g., Git commits vs. cloud autosave, or irrevocable crypto key loss), surface the difference explicitly with unmistakable visual signifiers and live previews!

### Evidence-Based Personas and Jobs-to-be-Done (JTBD)
Replace demographic fiction with **behavioral, evidence-backed archetypes** paired with **Jobs-to-be-Done (JTBD)**:
- **What belongs in an actionable engineering Persona (max 1 compact table per archetype)**:
  1. **Core Job Statement**: *"When `[situation]`, I want to `[motivation/task]`, so I can `[measurable outcome]`."*
  2. **Environment & Device Context**: Desktop 27" monitor + keyboard shortcuts vs. one-handed smartphone on flaky 4G in bright sunlight.
  3. **Frequency & Domain Fluency**: Daily expert (needs compact density, `Cmd+K`, bulk actions) vs. quarterly novice (needs explicit step-by-step guidance and safe defaults).
  4. **Top Blockers & Non-Negotiable Constraints**: Accessibility needs, permissions/approval boundaries, time pressure, offline constraints.
- **Keep active personas lean (`2–4` distinct behavioral roles)**: Label provisional pre-research assumptions explicitly as **Proto-Personas** and replace assumptions with real interview/support-ticket/analytics evidence as soon as users interact with the product!

### End-to-End User Journey Mapping and Service Blueprints
A **User Journey Map** traces a single primary persona completing one concrete end-to-end goal across time—including steps **outside** your app (receiving an email/SMS, switching to a 2FA app, plugging in a USB cable, waiting for a colleague's approval!):
- **Five required journey columns**: `Stage -> User Action -> Touchpoint / Channel -> Friction / Drop-off Risk -> Concrete Product / Engineering Fix`.
- **Service Blueprint extension** (crucial for engineers!): Add a **Backstage / System row** beneath every frontstage user step mapping the exact API call, async webhook, queue latency, or failure mode—exposing hidden gaps like *"User clicks Pay -> Stripe webhook takes 4s -> user lands on stale 'Unpaid' screen and double-clicks!"*

**Worked Example (unexecuted Git-tracked compact Journey + Backstage Blueprint excerpt):**

```markdown
<!-- Unexecuted example — Compact User Journey + Engineering Service Blueprint -->
| Stage | User Action | Touchpoint | Backstage System Event | Friction / Failure Risk | Concrete UX + Eng Fix |
|---|---|---|---|---|---|
| 1. Invite | Admin enters teammate email + role | Web Settings | `POST /v1/invites` -> Outbox -> Email | Admin forgets whether invite expired | Show `"Pending (expires in 7d)"` + Resend/Copy Link button |
| 2. Accept | Teammate clicks link on phone | Mobile Web | Verify signed token -> Auth/Passkey | User already has account under another email | Detect active session; offer `"Switch account"` cleanly |
| 3. First Task | Teammate opens workspace | Mobile Web | `GET /v1/projects` (scoped RBAC) | Blank empty screen with zero guidance | Actionable Empty State with `"Create first project"` CTA |
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low (1–2 hours to synthesize support logs, 5 user interviews, and a Markdown JTBD + Journey table inside `docs/ux/`).
- **Maintenance impact**: Update journeys whenever analytics or support tickets reveal a new drop-off stage; archive invalidated proto-personas rather than leaving stale slide decks around.
- **Testing strategy**: Convert the top 3–5 journey stages directly into **usability test tasks** ([Heuristics, Usability, and Error Prevention](./heuristics-usability-and-error-prevention.md)) and automated **E2E critical-path tests** (`knowledge.quality.end-to-end`).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Exposing raw DB/implementation jargon (`"Foreign key constraint failed on tenant_user_map"`, `"Enter hexadecimal SysEx byte 0x1F"`) directly to end users; creating 10 fictional demographic personas ("Millennial Mark") that dictate zero actual UI decisions; mapping only the "happy path" inside your UI while ignoring email delays, mobile context switches, auth expirations, and offline states; treating proto-personas as validated fact without testing real users.
- **Multi-agent guidance**: Keep a compact `docs/ux/personas-and-journeys.md` file in Git so product, design, and frontend agents ground density, mobile priority, microcopy, and empty/error states in real behavioral roles rather than generic assumptions.
- **Compatible approaches**: Pair with [Information Architecture](./information-architecture.md), [Heuristics, Usability, and Error Prevention](./heuristics-usability-and-error-prevention.md), and `knowledge.product.user-stories`.

## Simpler Alternatives and Migration Path

- **Minimal default**: 2–3 concise JTBD behavioral role cards (marked `proto` until validated with users) + 1 Markdown Journey/Backstage table per critical revenue or retention workflow.
- **Migration path**: Proto-JTBD cards + happy/failure journey table -> validate with 5 real user interviews / usability sessions -> link backstage stages to SLO alerts and funnel telemetry.
- **Validation checklist**:
  - [ ] UI terminology and flows match user mental models rather than internal DB/API implementation details.
  - [ ] Personas focus strictly on behavioral jobs, context/device, fluency, and constraints (zero demographic fluff) and label unvalidated assumptions as `proto`.
  - [ ] Critical journeys map cross-channel touchpoints, backstage system latencies, and failure/empty states.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://jnd.org/books/the-design-of-everyday-things-revised-and-expanded-edition/ | Don Norman | The Design of Everyday Things (Revised & Expanded ed., Basic Books, 2013) | 2026-12-21 | Conceptual models, user mental models, affordances, signifiers, constraints, and feedback |
| https://www.nngroup.com/articles/journey-mapping-101/ | Sarah Gibbons / NN/g | Journey Mapping 101 & Service Blueprints (current) | 2026-12-21 | End-to-end multi-touchpoint journey mapping and backstage system alignment |
| https://www.nngroup.com/articles/persona/ | Nielsen Norman Group (NN/g) | Personas Make Users Memorable — Evidence-Based vs. Fictional Personas (current) | 2026-12-21 | Ground-truth behavioral personas focused on goals, tasks, and context |
