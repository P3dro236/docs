---
id: knowledge.frontend.forms
title: "Frontend State Taxonomy and Accessible, Resilient Forms Engineering"
kind: knowledge
domain: frontend
status: active
version: 0.1.0
aliases: [frontend-state, server-state, tanstack-query, forms, form-validation, optimistic-ui, accessibility-forms, knowledge.frontend.state]
covers: [knowledge.frontend.state, knowledge.frontend.forms]
tags: [frontend, state, forms, ux, accessibility, validation]
depends_on: [core.design-policy, knowledge.architecture.mvc, knowledge.ux.nielsen]
related: [knowledge.frontend.react, knowledge.backend.pagination, knowledge.design.accessibility]
sources: ["https://tanstack.com/query/latest/docs/framework/react/overview", "https://www.w3.org/TR/WCAG22/#identify-input-purpose", "https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Forms"]
updated: 2026-12-21
---

# Frontend State Taxonomy and Accessible, Resilient Forms Engineering

## Problem, Applicability, and Counterexamples

Stops frontend codebases from collapsing into tangled global stores full of stale server data—and turns forms (the highest-friction, highest-revenue surface in most web apps) into fast, accessible, double-submit-safe workflows that never wipe user input on error.

**When to use**: Every interactive frontend managing remote API data, filters, drafts, auth state, or user-submitted forms.

**When to avoid / Counterexamples**:
- **Do NOT install Redux/Zustand/Pinia solely to cache GET responses from your REST API**—remote server state has caching, background refetching, deduplication, pagination, and invalidation semantics that dedicated server-cache tools (`TanStack Query`, `SWR`, `httpResource`) solve far better!
- **Do NOT disable the Submit button permanently on invalid forms without explaining *why***—disabled submit buttons trap keyboard/screen-reader users who have no idea which field failed; allow clicking Submit to trigger clear inline errors and move focus to the first invalid field!

## Mechanism and Worked Example

### Four-Tier Frontend State Taxonomy (URL, Server Cache, Local UI, Shared Client)
Before writing any state hook or store, classify the state strictly into one of four distinct tiers:
| State Tier | Examples | Authoritative Home | Avoid |
|---|---|---|---|
| **1. URL / Navigation State** | Active route, entity ID, search query, table sort/filters, modal tab | Browser URL (`searchParams` / router) | Duplicating URL params into local `useState` (sync bugs!) |
| **2. Server / Async Cache State** | User profile, invoices list, permissions, search results | Dedicated server-cache layer (**TanStack Query**, **SWR**, framework loaders / `httpResource`) | Copying API responses into global Redux/Context stores |
| **3. Local Component UI State** | Input draft, dropdown open/closed, hover/disclosure toggle | Co-located component state (`useState`, `$state`, `ref`, `signal`) | Lifting ephemeral UI toggles into app-wide stores |
| **4. Shared Client State** *(keep tiny!)* | Active theme, multi-pane workbench layout, audio transport/playback, undo history, unsaved multi-step wizard draft | Small scoped store (**Zustand**, **Pinia**, **Signals**, **XState**) | Giant monolithic global store mixing all 4 tiers |

**Derived State Invariant**: Never store values that can be computed cleanly from existing state (`filteredItems`, `cartTotalCents`, `isValid`)—compute them during render (or via `$derived`/`computed` signals) to eliminate out-of-sync state bugs permanently!

### Accessible Forms Engineering: Validation Timing, Progressive Enhancement, and Double-Submit Defense
1. **Native HTML Form Foundations**: Always wrap inputs in real `<form>` with `<label for="id">`, explicit `name`, semantic `type` (`email`, `tel`, `url`, `number`—use `type="text" inputmode="numeric"` for credit cards/postal codes/OTPs instead of `type="number"` which adds accidental scroll-wheel increments and strips leading zeros!), and **`autocomplete`** attributes (`autocomplete="email"`, `"given-name"`, `"one-time-code"`, `"current-password"` — satisfies WCAG `1.3.5 Identify Input Purpose` and enables password managers!).
2. **Validation Timing — *"Reward Early, Punish Late"***:
   - Never scream `"Invalid email!"` on keystroke #1 before the user finishes typing!
   - Validate a field initially on **`blur`** (when the user leaves the field) or on **`submit`**; once an error is shown, re-validate **live on `input`** so the error disappears the exact millisecond the user fixes it!
   - Share one declarative schema (**Zod** / **Valibot** / JSON Schema) between client UX hints and mandatory server-side validation (`knowledge.backend.validation`)—never trust client-side validation for security!
3. **Accessible Error Wiring & Focus Recovery**:
   - Link every invalid input to its error message via **`aria-invalid="true"`** and **`aria-describedby="email-error"`**; pair red styling with an explicit error icon + constructive 3-part microcopy ([Microcopy](../ux/microcopy-and-deceptive-patterns.md)).
   - On failed submit, **preserve 100% of entered values**, auto-expand any collapsed `<details>` containing an error, display an accessible top summary if the form is long, and move keyboard focus to the **first invalid input**!
4. **Double-Submit Defense, Pending UI & Optimistic Rollback**:
   - Guard in-flight mutations via an `isSubmitting` lock + **idempotency key** (`Idempotency-Key` generated once per form intent, reset only on new edits!) so rapid double-clicks or flaky mobile retries never create duplicate orders!
   - Keep button text readable with `aria-busy="true"` during pending submits; apply **Optimistic UI** *only* for high-probability low-risk actions (likes, toggle complete, reorder) with clean automatic rollback + error toast on server rejection—never optimistically fake irreversible payments!
5. **Dirty-Draft Protection**: Autosave long forms/editors locally (`sessionStorage` / IndexedDB) and warn via `beforeunload` *only* when the form has genuine unsaved modifications (`isDirty && !isSubmitting`).

**Worked Example (unexecuted accessible form field contract + double-submit guard in HTML/TypeScript):**

```html
<!-- Unexecuted example — WCAG 2.2 AA accessible form control (label, autocomplete, inputmode, aria-describedby) -->
<div class="field">
  <label for="invoice-amount">Amount (cents)</label>
  <input
    id="invoice-amount"
    name="amountCents"
    type="text"
    inputmode="numeric"
    autocomplete="off"
    aria-invalid="true"
    aria-describedby="invoice-amount-hint invoice-amount-err"
    required
  />
  <p id="invoice-amount-hint" class="hint">Enter whole minor units (e.g., 4900 for $49.00).</p>
  <p id="invoice-amount-err" class="error" role="alert">Amount must be a positive whole number.</p>
</div>
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low (adopt 1 server-cache library + 1 schema-driven form helper like React Hook Form + Zod, SvelteKit `use:enhance`, or Angular Signal Forms + native HTML attributes).
- **Performance & scalability**: Uncontrolled DOM inputs (or fine-grained Signals) avoid re-rendering an entire 50-field form on every single keystroke—crucial for keeping INP `< 200ms`!
- **Testing strategy**: Integration-test forms via Testing Library / Playwright using user-visible labels (`getByLabelText`, `getByRole('button')`): test keyboard-only submission, `blur` -> fix live-clear timing, focus jump to first invalid field, preserved values on server `422` RFC 9457 error, and double-click deduplication.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Storing remote API data inside React Context / global Redux (manual loading/stale/race-condition bugs!); storing derived totals in separate state; using `<input type="number">` for ZIP codes, phone numbers, or OTPs (strips leading `0`s and changes value on mouse-wheel scroll!); disabling Submit buttons without clear inline feedback; clearing all inputs when 1 field fails server validation; validating harshly on keystroke #1; blocking paste in password/OTP fields (fails WCAG `3.3.8`!).
- **Multi-agent guidance**: Enforce the 4-tier state taxonomy in code review (reject global stores used as API caches), require shared Zod/Valibot validation schemas, mandate `inputmode="numeric"` over `type="number"` for non-quantity digits, and require double-submit guards + `aria-describedby` error wiring on every form.
- **Compatible approaches**: Pair with [Error Contracts and Validation](../backend/error-contracts-validation-and-pagination.md), [Heuristics and Error Prevention](../ux/heuristics-usability-and-error-prevention.md), and [React](./react.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: URL params (router) + **TanStack Query** (server cache) + local component state + native `<form>` with Zod validation on `blur`/submit (upgrading to React Hook Form / Signal Forms / SvelteKit Form Actions for multi-field dynamic forms).
- **Migration path**: Native `<form>` + server action -> add client-side Zod `blur`/submit hints & live error clearing -> add TanStack Query + tiny Zustand/Signal store only when cross-tree client state actually emerges.
- **Validation checklist**:
  - [ ] Every piece of state lives cleanly in its proper tier (URL, Server Cache, Local UI, or minimal Shared Client) with zero redundant derived state.
  - [ ] Every form input has a permanent `<label for>`, appropriate `autocomplete`/`inputmode`, and `aria-invalid`/`aria-describedby` error links.
  - [ ] Validation fires on `blur`/submit (clears live on fix), preserves entered values on error, and moves focus to the first invalid field.
  - [ ] Submissions guard against double-clicks with pending state + idempotency keys and never block password pasting.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://tanstack.com/query/latest/docs/framework/react/overview | TanStack | TanStack Query Documentation (current) | 2026-12-21 | Separating asynchronous server cache state from synchronous client UI state |
| https://www.w3.org/TR/WCAG22/#identify-input-purpose | W3C WAI | WCAG 2.2 — 1.3.5 Identify Input Purpose, 3.3.1 Error Identification, 3.3.3 Error Suggestion & 3.3.8 Accessible Auth | 2026-12-21 | Normative autocomplete, accessible error identification, and non-blocked credential pasting |
| https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Forms | MDN Web Docs | Web Forms Guide: Native Controls, inputmode & Constraint Validation (current) | 2026-12-21 | Semantic HTML form attributes, inputmode numeric keyboards, and progressive enhancement |
