---
id: knowledge.ux.microcopy
title: "Actionable UI Microcopy and Avoiding Deceptive Design Patterns (Dark Patterns)"
kind: knowledge
domain: ux
status: active
version: 0.1.0
aliases: [microcopy, ux-writing, error-messages, empty-states, dark-patterns, deceptive-patterns, dsa-art-25]
covers: [knowledge.ux.microcopy, knowledge.ux.dark-patterns]
tags: [ux, microcopy, dark-patterns, ethics, compliance, copywriting]
depends_on: [core.design-policy, knowledge.security.privacy]
related: [knowledge.ux.nielsen, knowledge.ux.error-prevention, knowledge.security.consent]
sources: ["https://eur-lex.europa.eu/eli/reg/2022/2065/oj", "https://www.edpb.europa.eu/our-work-tools/our-documents/guidelines/guidelines-032022-deceptive-design-patterns-social-media_en", "https://www.ftc.gov/reports/bringing-dark-patterns-light", "https://www.nngroup.com/articles/error-message-guidelines/"]
updated: 2026-12-21
---

# Actionable UI Microcopy and Avoiding Deceptive Design Patterns (Dark Patterns)

## Problem, Applicability, and Counterexamples

Turns small interface strings (button labels, field hints, error messages, empty states, confirmation dialogs) into clear task guidance that prevents confusion—while strictly prohibiting manipulative "dark patterns" that erode user trust and trigger severe regulatory enforcement.

> **Legal Advisory Notice**: References to the **EU Digital Services Act (Regulation (EU) 2022/2065, Article 25)**, **Unfair Commercial Practices Directive (UCPD)**, **GDPR/LGPD**, **EDPB Guidelines 03/2022**, and **FTC** enforcement summarize UX/engineering risk boundaries only and do **not** constitute legal advice. Consent banners, subscription cancellation flows, pricing disclosures, and consumer-protection compliance require review by qualified legal counsel.

**When to use**: Every button, form field, error alert, empty state, onboarding screen, pricing/checkout screen, consent banner, and account-cancellation flow.

**When to avoid / Counterexamples**:
- Never treat microcopy as a cosmetic afterthought filled with `Lorem ipsum` or generic `"Submit"` / `"Something went wrong"` placeholders to be "fixed later"—unclear copy directly causes user errors, support tickets, and abandonment!

## Mechanism and Worked Example

### Actionable UI Microcopy: Labels, Buttons, Errors, and Empty States
Apply four high-craft UX writing rules across every component:
1. **Specific Verb + Noun Action Buttons**: Label buttons with the exact consequence of clicking them—**`"Delete Project"` / `"Keep Project"`** instead of ambiguous **`"OK"` / `"Cancel"`** (which forces users to re-read the modal title to figure out whether `"Cancel"` cancels the subscription or cancels closing the modal!).
2. **Constructive 3-Part Error Messages**: Every error message states: **(a) What failed** in plain user terms, **(b) Why** (without blaming the user or dumping raw stack codes), and **(c) Exact next step to fix it**.
   - *Bad*: `"Invalid input (ERR_422)"` or `"You entered a bad password!"`
   - *Good*: `"Password needs at least 15 characters (or 8+ with two-factor authentication). Paste from a password manager or add 4 more characters."`
3. **Permanent Labels + Useful Hints (Not Placeholder-Only!)**: Keep field `<label>` permanently visible above the input; use brief helper text below for format/privacy rationale (*"Used only for billing receipts"*); reserve `placeholder` strictly for optional non-essential examples (never for required formatting instructions!).
4. **Actionable Empty States**: Never show a dead blank table or `"No data."` Explain briefly what lives here and offer the immediate next action (*"No API keys yet. Create a scoped key to authenticate CI pipelines." + `[Create API Key]`*).
5. **Localization & Conciseness Hygiene**: Write concise, unambiguous English (or target locale) in active voice with zero idioms/slang, allow **~30–40% horizontal text expansion** for Portuguese/German/French translations (`knowledge.frontend.localization`), and never concatenate translated string fragments (`"Delete " + count + " item"` breaks grammatical plurals—use ICU MessageFormat!).

### Ethical UX and Eliminating Deceptive Design Patterns (DSA Art. 25 / EDPB)
**Deceptive design patterns** (often called "dark patterns") manipulate or obstruct users into making choices against their genuine intent—now explicitly prohibited or heavily sanctioned across major jurisdictions (**EU Digital Services Act Regulation (EU) 2022/2065 Art. 25**, **UCPD**, **GDPR**, **EDPB Guidelines 03/2022 v2.0** adopted Feb 14, 2023, **LGPD** consent/transparency principles, and US **FTC** unfair/deceptive acts enforcement):

#### Six EDPB Deceptive Categories & Concrete Engineering Bans
| Category (EDPB 03/2022 v2.0) | Prohibited Deceptive Pattern | Ethical Task-First Replacement |
|---|---|---|
| **Overloading** | Continuous nagging prompts (`"Allow notifications?"` every visit), privacy mazes across 8 menus | Ask once contextually; respect `"No"` durably; surface privacy controls in 1 clean screen |
| **Skipping** | **Pre-checked opt-in boxes** (marketing emails, non-essential tracking, paid add-on insurance) | Unchecked by default; explicit affirmative opt-in (`knowledge.security.consent`) |
| **Stirring** | **Confirmshaming** (*"No thanks, I prefer paying full price and losing money"*), fake countdown timers / fabricated scarcity (*"Only 1 left!"* hardcoded) | Neutral, respectful decline labels (*"No thanks"*, *"Continue without add-on"*); real live inventory only |
| **Obstructing** | **Roach Motel** (1-click online signup, but cancellation requires calling a phone line or navigating 6 hidden screens); asymmetric cookie banners (bright 1-click `"Accept All"` vs. 4-click hidden `"Reject"`) | **Symmetric effort**: cancellation and consent rejection take the **same clicks and equal visual clarity** as signup/acceptance! |
| **Fickle** | Inconsistent toggle meanings, moving settings unpredictably, language switching to English on legal/cancel screens | Consistent controls, clear URLs, full localization across billing & privacy flows |
| **Left in the Dark** | **Drip pricing / hidden fees** revealed only at final payment click; ambiguous double-negative checkboxes (*"Uncheck to not opt out of partner sharing"*) | Upfront all-in pricing (taxes/fees disclosed early); plain positive statements |

**Worked Example (unexecuted ethical symmetric consent banner & specific dialog copy in HTML):**

```html
<!-- Unexecuted example — Symmetric cookie/privacy choice (zero visual coercion or confirmshaming) -->
<aside role="region" aria-label="Cookie preferences" class="consent-bar">
  <p>We use essential cookies to keep you signed in. Optional analytics help us fix bugs and measure page speed.</p>
  <div class="consent-actions">
    <button type="button" class="btn-secondary">Reject optional</button>
    <button type="button" class="btn-secondary">Customize</button>
    <button type="button" class="btn-secondary">Accept all</button>
  </div>
</aside>
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Negligible—ethical symmetric flows and clear microcopy actually *reduce* custom trick-UI code, prevent regulatory fines/chargebacks, and lower customer-support volume.
- **Maintenance impact**: Keep shared UI copy in centralized i18n message catalogs (ICU MessageFormat) rather than scattered hardcoded literals so product/legal/UX reviewers can audit wording cleanly.
- **Testing strategy**: Audit all consent, billing, subscription-cancellation, and deletion flows with a **Symmetry Check** (count clicks to opt-in vs. opt-out, subscribe vs. cancel) and review every modal/error string for verb+noun clarity and zero double negatives.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Using `"Cancel"` / `"OK"` on destructive dialogs (classic ambiguity trap); blaming users in error messages; showing raw `500 Internal Server Error` or database error text; shipping pre-checked newsletter/add-on checkboxes; hiding `"Reject All"` behind `"Manage Preferences -> Scroll -> Toggle 12 switches -> Save"`; adding fake urgency countdowns; making subscription cancellation harder than signup (triggers chargebacks and regulatory enforcement!).
- **Multi-agent guidance**: Forbid agents from writing confirmshaming copy, pre-checked marketing/tracking boxes, asymmetric cookie/cancel UIs, or ambiguous `"OK"`/`"Yes"` modal buttons; require specific verb+noun labels and constructive 3-part error copy on every UI PR.
- **Compatible approaches**: Pair with [Privacy Engineering, GDPR, and LGPD](../security/privacy-lgpd-and-gdpr.md), [Heuristics, Usability, and Error Prevention](./heuristics-usability-and-error-prevention.md), and `knowledge.frontend.localization`.

## Simpler Alternatives and Migration Path

- **Minimal default**: Verb+noun button labels + constructive 3-part inline error copy + actionable empty states + strict zero-deceptive-pattern gate (equal visual weight & click symmetry on consent/billing/cancellation).
- **Migration path**: Audit top error messages, empty states, consent banners, and billing cancellation flows -> replace ambiguous `OK`/`Cancel` and asymmetric flows -> centralize copy into ICU MessageFormat i18n bundles for consistent review.
- **Validation checklist**:
  - [ ] Modal/action buttons use specific Verb + Noun labels (zero ambiguous `OK`/`Cancel` pairs).
  - [ ] Error messages explain what happened, why, and how to fix in plain language (zero raw stack/error codes).
  - [ ] Zero pre-checked non-essential opt-ins, zero confirmshaming, zero fake scarcity, zero hidden drip fees.
  - [ ] Consent rejection and subscription cancellation match opt-in/signup in click count and visual clarity (reviewed by legal counsel where regulated).

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://eur-lex.europa.eu/eli/reg/2022/2065/oj | European Parliament & Council | Regulation (EU) 2022/2065 — Digital Services Act (DSA), Article 25 | 2026-12-21 | Statutory prohibition on deceptive/manipulative online interface designs distorting free informed decisions |
| https://www.edpb.europa.eu/our-work-tools/our-documents/guidelines/guidelines-032022-deceptive-design-patterns-social-media_en | European Data Protection Board (EDPB) | Guidelines 03/2022 on Deceptive Design Patterns — Version 2.0 (Adopted Feb 14, 2023) | 2026-12-21 | Six canonical categories of deceptive patterns (Overloading, Skipping, Stirring, Obstructing, Fickle, Left in the Dark) |
| https://www.ftc.gov/reports/bringing-dark-patterns-light | U.S. Federal Trade Commission (FTC) | Bringing Dark Patterns to Light Staff Report (2022, enduring enforcement reference) | 2026-12-21 | Regulatory taxonomy of drip pricing, roach-motel cancellation obstruction, and deceptive defaults |
| https://www.nngroup.com/articles/error-message-guidelines/ | Nielsen Norman Group (NN/g) | Error Message Guidelines & Microcopy Best Practices (current) | 2026-12-21 | Plain-language, constructive, blame-free error messages and explicit action labels |
