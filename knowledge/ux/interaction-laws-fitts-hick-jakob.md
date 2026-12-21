---
id: knowledge.ux.fitts
title: "Empirical Interaction Laws: Fitts's Law, Hick-Hyman Law, and Jakob's Law"
kind: knowledge
domain: ux
status: active
version: 0.1.0
aliases: [fitts-law, hicks-law, hick-hyman, jakobs-law, ux-laws, knowledge.ux.fitts--target-size, choice-overload, knowledge.ux.hick, knowledge.ux.jakob]
covers: [knowledge.ux.fitts, knowledge.ux.hick, knowledge.ux.jakob]
tags: [ux, fitts, hick, jakob, ergonomics, interaction-design]
depends_on: [core.design-policy, knowledge.design.accessibility]
related: [knowledge.ux.cognitive-load, knowledge.ux.information-architecture, knowledge.design.spacing]
sources: ["https://psycnet.apa.org/record/1955-02059-001", "https://journals.sagepub.com/doi/10.1080/17470215208416600", "https://www.nngroup.com/videos/jakobs-law-internet-ux/", "https://www.w3.org/TR/WCAG22/#target-size-minimum"]
updated: 2026-12-21
---

# Empirical Interaction Laws: Fitts's Law, Hick-Hyman Law, and Jakob's Law

## Problem, Applicability, and Counterexamples

Grounds everyday UI geometry, menu sizing, and pattern selection in reproducible human-factors psychology—making frequent actions fast and effortless, keeping destructive actions safely separated, reducing choice friction, and avoiding gratuitous reinvention of familiar UI conventions.

**When to use**: Sizing buttons and touch targets, placing toolbars/CTAs/destructive buttons, designing dropdowns/pricing tiers/navigation menus, and deciding when to follow standard conventions vs. invent a custom interaction.

**When to avoid / Counterexamples**:
- **Never misapply Hick's Law to delete genuinely needed options** or hide 20 alphabetical country names behind 4 arbitrary sub-menus—alphabetical/searchable lists or categorized groupings scale far better than forcing extra navigation hops!
- **Never use Jakob's Law as an excuse to copy a broken industry anti-pattern** (e.g., copying competitor cookie dark patterns or poor mobile form UX)—follow conventions where they accelerate task transfer, innovate only where measurable task efficiency improves clearly.

## Mechanism and Worked Example

### Fitts's Law: Target Size, Distance, Edge Pinning, and Destructive Separation
Formulated by Paul Fitts (1954) and standardized in **ISO 9241-9 / 9241-411**: movement time $MT$ to acquire a target scales logarithmically with distance $D$ divided by target width $W$:
$$MT = a + b \log_2\!\left(\frac{D}{W} + 1\right)$$
**Direct UI engineering consequences**:
1. **Make frequent primary targets generous and close**: Full clickable row/label hit areas (attach `<label>` cleanly to checkboxes/radios so clicking the text toggles the control!), minimum **`24×24 CSS px`** (WCAG 2.2 AA `2.5.8`) and **`44–48px`** comfort height on primary mobile touch buttons, placed within comfortable thumb reach (bottom action bars/sheets on mobile, contextual inline actions near the item being edited on desktop).
2. **Exploit screen edges & corners on desktop**: Screen borders have "infinite effective width" because the pointer stops at the edge—top menu bars, pinned edge scrollbars, and corner triggers acquire dramatically faster than tiny floating targets `4px` off the edge!
3. **Apply *Inverse Fitts's Law* to destructive actions**: Intentionally place irreversible destructive actions (`Delete Workspace`, `Revoke Key`) **farther** from primary confirmation buttons (e.g., separated visually on the opposite side or inside a dedicated Danger Zone) with clear spacing (`>= 12–16px` gap) so motor slips never trigger accidental deletions!

### Hick-Hyman Law: Choice Architecture and Decision Latency
Established by Hick (1952) and Hyman (1953): reaction/decision time $RT$ increases logarithmically with the number and entropy of unfamiliar alternatives:
$$RT = a + b \log_2(n + 1)$$
**Important nuance often missed**: Hick's Law governs **unfamiliar, unorganized choices**. Experts scanning a *familiar, well-ordered* list (or typing into a `Cmd+K` filter) bypass linear scanning!
**Direct UI engineering consequences**:
1. **Highlight a clear recommended option**: In pricing tables, plan pickers, or multi-action dialogs, visually emphasize 1 recommended default (`Best for teams`, primary filled CTA) to collapse decision friction immediately.
2. **Group & categorize large sets**: Break 15 unorganized sidebar links into 3–4 clearly labeled semantic groups of 3–5 items (cuts effective search depth dramatically without deleting capabilities).
3. **Filterable search for large known lists (`n > 10–15`)**: Replace giant 200-item `<select>` dropdowns with a keyboard-accessible searchable combobox (keeping common top items pinned at the top).

### Jakob's Law: Leveraging Platform Conventions vs. Justified Innovation
Formulated by Jakob Nielsen (2000): *"Users spend most of their time on other sites, so they prefer your site to work the same way as all the other sites they already know."*
- **Follow established mental conventions automatically**: Top-left brand logo links Home; top-right account/profile menu; magnifying glass = Search; gear = Settings; `Cmd/Ctrl+K` = Quick command palette (dev/SaaS tools); `Esc` closes modals/popovers; `Ctrl/Cmd+Z` undoes; underline/distinct styling indicates links; mobile bottom navigation for primary sections.
- **When breaking convention IS justified**: Only when the novel interaction delivers a **demonstrably superior task outcome** (e.g., direct visual canvas manipulation in Figma or specialized audio-rack patch routing in a DSP app)—and when you do innovate, provide subtle inline onboarding signifiers and preserve familiar keyboard/accessibility escape hatches!

**Worked Example (unexecuted Fitts + Inverse-Fitts dialog footer layout in HTML/CSS):**

```html
<!-- Unexecuted example — Primary action comfortable & aligned; destructive action spatially separated -->
<footer class="dialog-actions">
  <button type="button" class="btn-danger-ghost">Delete Draft</button>
  <div class="dialog-actions-primary">
    <button type="button" class="btn-secondary">Cancel</button>
    <button type="submit" class="btn-primary">Save Changes</button>
  </div>
</footer>
```

```css
/* Unexecuted example — Generous 44px touch targets + Inverse-Fitts separation for Delete */
.dialog-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: var(--space-4);
}
.dialog-actions-primary { display: flex; gap: var(--space-3); margin-inline-start: auto; }
.dialog-actions button  { min-height: 2.75rem; padding-inline: var(--space-4); }
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Zero extra engineering cost—pure spatial placement, sizing tokens, and convention adherence.
- **Performance & scalability**: Following platform conventions and native OS/HTML controls cuts custom JS complexity and support/onboarding documentation costs dramatically.
- **Testing strategy**: Measure task completion time and misclick rates on mobile devices (thumb reach + adjacent button spacing); verify keyboard shortcuts (`Esc`, `Enter`, `Cmd+K`) match platform norms; verify `>= 24×24px` (`44×44px` primary) target bounds programmatically.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Putting `"Delete"` directly adjacent to `"Save"` with identical visual weight (`4px` gap -> accidental deletions!); tiny `16×16px` icon close buttons with zero padding on mobile; making checkboxes clickable only on the 14px box instead of the entire `<label>` text; misquoting Hick's Law to bury 12 clear categorized navigation items inside 4 vague submenus; inventing cute non-standard icons for Settings/Search/Close without visible text labels (violates Jakob's Law!).
- **Multi-agent guidance**: Instruct UI agents to enforce `>= 44px` primary touch targets, spatially separate destructive actions from primary confirmation actions, group menus `> 7` items into labeled categories or searchable comboboxes, and default to standard platform conventions unless a product spec explicitly justifies custom interaction design.
- **Compatible approaches**: Pair with [Accessibility in Design](../design/accessibility.md), [Cognitive Load and Progressive Disclosure](./cognitive-load-and-progressive-disclosure.md), and [Heuristics, Usability, and Error Prevention](./heuristics-usability-and-error-prevention.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Standard OS/web navigation conventions (Jakob) + `44px` primary / `>= 24px` minimum targets with separated destructive buttons (Fitts) + `<= 5–7` grouped choices or searchable comboboxes with 1 highlighted default (Hick).
- **Migration path**: Audit top 5 user flows for misclick clusters (Fitts), choice hesitation (Hick), and non-standard icon confusion (Jakob) -> adjust layout geometry and labels without backend changes.
- **Validation checklist**:
  - [ ] Primary interactive targets meet `>= 44px` mobile comfort (`>= 24px` WCAG 2.2 AA floor) with full clickable `<label>` hit areas.
  - [ ] Destructive actions are spatially and visually separated from primary affirmative buttons.
  - [ ] Large option sets (`> 7–10`) are categorized, default-highlighted, or searchable.
  - [ ] Navigation, icons, and keyboard shortcuts honor platform conventions unless justified by measurable task gain.

> **Verification note (Stage 3C — WCAG 2.2 SC 2.5.8):** The WCAG 2.2 Level AA minimum target size is **24×24 CSS px** (with spacing/inline/essential exceptions). Larger targets (such as `44×44` or `48×48` px) are recommended ergonomics / AAA-adjacent guidelines, not universal Level AA minimums.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://psycnet.apa.org/record/1955-02059-001 | Paul M. Fitts | The Information Capacity of the Human Motor System in Controlling the Amplitude of Movement, J. Exp. Psychol. (1954) | 2026-12-21 | Original empirical logarithmic target-size and distance acquisition law |
| https://journals.sagepub.com/doi/10.1080/17470215208416600 | William Edmund Hick | On the Rate of Gain of Information, Quarterly Journal of Experimental Psychology (1952) | 2026-12-21 | Empirical logarithmic relationship between stimulus alternatives and decision reaction time |
| https://www.nngroup.com/videos/jakobs-law-internet-ux/ | Jakob Nielsen / NN/g | Jakob's Law of Internet User Experience (2000 / updated) | 2026-12-21 | Mental model transfer across websites and minimizing learning overhead via conventions |
| https://www.w3.org/TR/WCAG22/#target-size-minimum | W3C WAI | WCAG 2.2 — 2.5.8 Target Size (Minimum) | 2026-12-21 | 24x24 CSS px normative minimum interactive target size and spacing rules |
