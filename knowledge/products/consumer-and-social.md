---
id: knowledge.products.consumer
title: "Consumer Applications and Social Platforms: Mobile Ergonomics, Feeds, Trust & Safety"
kind: knowledge
domain: products
status: active
version: 0.1.0
aliases: [consumer-apps, consumer-ux, social-platforms, feeds, moderation, trust-and-safety, notifications, knowledge.products.social]
covers: [knowledge.products.consumer, knowledge.products.social]
tags: [products, consumer, social, mobile-first, privacy, safety]
depends_on: [core.design-policy, core.security-policy, knowledge.security.privacy, knowledge.ux.microcopy]
related: [knowledge.platforms.mobile, knowledge.backend.pagination, knowledge.backend.resilience]
sources: ["https://eur-lex.europa.eu/eli/reg/2022/2065/oj", "https://www.nngroup.com/articles/mobile-app-onboarding/", "https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html"]
updated: 2026-12-21
---

# Consumer Applications and Social Platforms: Mobile Ergonomics, Feeds, Trust & Safety

## Problem, Applicability, and Counterexamples

Builds delightful, effortless mobile-first consumer and community products that achieve rapid first-use comprehension and healthy organic retention—while embedding trust, privacy-by-default, and anti-abuse moderation structurally from day one rather than bolting safety on after harassment or spam strikes.

**When to use**: Everyday B2C mobile/web apps (media, travel, fitness, lifestyle, booking, marketplaces) and community/social products (profiles, feeds, comments, messaging, creator clubs).

**When to avoid / Counterexamples**:
- **Never engineer manipulative engagement loops** (fabricated unread red dots, infinite-scroll dark patterns trapping minors, non-consensual contact-list spam invites, or buried account deletion)—deceptive retention spikes short-term clicks while destroying long-term brand trust and triggering **EU DSA / GDPR / LGPD / FTC** enforcement ([Microcopy and Deceptive Patterns](../ux/microcopy-and-deceptive-patterns.md))!

## Mechanism and Worked Example

### Consumer Products: Zero-Friction Onboarding, Mobile Thumb Ergonomics, and Retention
Consumer users tolerate near-zero learning friction—if value isn't clear in 30 seconds on a smartphone, they uninstall:
1. **Value-Before-Wall Onboarding**: Let visitors browse, preview, or complete a meaningful first step *before* demanding account creation (defer signup until saving/syncing/purchasing, and support 1-tap Passkeys / OAuth PKCE alongside email!). Never dump a 6-slide non-skippable intro carousel on launch!
2. **One-Handed Mobile Thumb Ergonomics**: Place primary navigation (3–5 clear labeled tabs) and key CTAs inside the lower thumb arc, keep touch targets `>= 44×44px`, use native-feeling bottom sheets with clear `Close` buttons, and load fast over flaky 4G (`< 2s` interactive, graceful offline empty/cached states).
3. **Respectful Notification Hygiene**: Ask for OS push/location permissions *only* at the exact contextual moment the user taps a feature needing it (with a plain pre-prompt explaining value)—never fire raw OS permission popups 1 second after app install! Provide granular opt-in notification categories (Security/Transactional vs. Replies vs. Marketing) and easy 1-tap mute/unsubscribe.

### Social Platforms: Feeds, Privacy Defaults, Moderation, and Anti-Abuse Architecture
Any product enabling **User-Generated Content (UGC)**—comments, profiles, uploads, DMs, public feeds—becomes an instant target for spam, bots, CSAM/illegal content, impersonation, and harassment. Engineer four mandatory safety foundations *before* opening public signups:
1. **Privacy-by-Default & Explicit Audience Scope**: Every composer/post control MUST show unmistakably *who can see this* (`Public`, `Followers only`, `Private`), default sensitive settings conservatively (especially for minors/DMs from strangers), and expose frictionless self-service export + cascading account deletion ([Privacy Engineering, GDPR, and LGPD](../security/privacy-lgpd-and-gdpr.md)).
2. **First-Class User Safety Controls (Always <= 2 Taps Away)**:
   - **Block** (immediately severs visibility, mentions, DMs, and replies bilaterally), **Mute** (silences without notifying the other user—crucial for de-escalation!), and **Report** (structured reason taxonomy flowing directly into a moderation queue with immutable snapshot evidence—even if the abuser deletes the post 5 seconds later!).
3. **Moderation Queue & Defense-in-Depth Anti-Abuse**:
   - **Pre-publish automated hygiene**: Strict rate limits on new accounts (`knowledge.backend.rate-limits`), link/URL throttling for brand-new signups, magic-byte + sandboxed image/video pipelines (`knowledge.security.uploads`), and automated XSS/HTML sanitization on every UGC text field.
   - **Human moderation workbench**: Audit-logged triage queue (`Approve`, `Hide/Remove with reason`, `Temp Suspend`, `Ban`) paired with transparent user **Notice & Appeal** records (aligned with **EU DSA** notice-and-action principles—confirm statutory obligations with legal counsel!).
4. **Resilient Feed Architecture**: Back timelines with deterministic keyset cursor pagination (`(created_at DESC, id DESC)`), virtualized scroll lists (preserving scroll position on Back!), explicit `"New posts available"` banner pill instead of violently jumping the scroll viewport while someone is reading, and optional **chronological (non-algorithmic) feed view**!

**Worked Example (append-only report evidence, retention purge & bilateral block table; run on PostgreSQL 17):**

```sql
-- One row per direction. Reads must check both: (viewer, author) and (author, viewer).
CREATE TABLE user_blocks (
  blocker_id UUID NOT NULL,
  blocked_id UUID NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  PRIMARY KEY (blocker_id, blocked_id),
  CHECK (blocker_id <> blocked_id)
);

CREATE TABLE moderation_reports (
  id UUID PRIMARY KEY,
  reporter_id UUID NOT NULL,
  target_type TEXT NOT NULL CHECK (target_type IN ('post', 'comment', 'profile', 'message')),
  target_id UUID NOT NULL,
  reason_code TEXT NOT NULL,
  content_snapshot JSONB NOT NULL,
  status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'actioned', 'dismissed')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  purge_after TIMESTAMPTZ NOT NULL, -- from the retention policy; extend it for a legal hold
  CHECK (purge_after > created_at)
);

-- The application may add reports and change their status. It cannot edit or delete evidence.
CREATE ROLE moderation_app NOLOGIN;
GRANT SELECT, INSERT ON moderation_reports TO moderation_app;
GRANT UPDATE (status) ON moderation_reports TO moderation_app;

-- The retention job may only delete rows that are due, even if its query is wrong.
CREATE ROLE moderation_purge NOLOGIN;
GRANT SELECT, DELETE ON moderation_reports TO moderation_purge;
CREATE FUNCTION forbid_early_purge() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF OLD.purge_after > now() THEN
    RAISE EXCEPTION 'report % is under retention until %', OLD.id, OLD.purge_after;
  END IF;
  RETURN OLD;
END $$;
CREATE TRIGGER moderation_reports_retention BEFORE DELETE ON moderation_reports
  FOR EACH ROW EXECUTE FUNCTION forbid_early_purge();
```

This protects evidence from the application, not from the table owner or a superuser, who can disable the trigger. The application must not connect as the owner. If the evidence has to withstand an administrator, also write it to storage with object lock. Snapshots contain personal data of the reporter and the reported person: restrict who can read them, log each read, and set `purge_after` from a period that legal counsel has confirmed.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Medium for consumer apps; High ongoing operational commitment for social/UGC platforms (moderation staffing/tooling, spam/bot defense, media CDN & transcoding costs, legal takedown compliance).
- **Performance & scalability**: Social feeds scale cleanly via fan-out-on-write (for normal users) + fan-out-on-read (for celebrity accounts with > 50k followers), cursor pagination, and CDN-cached responsive media (`AVIF`/`WebP` + short video HLS).
- **Testing strategy**: Test onboarding drop-off on 375px mobile devices over throttled 4G; security-test UGC inputs against XSS, SSRF link-preview attacks, and malicious uploads; verify Block immediately removes all visibility across feeds, search, DMs, and notifications!

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Launching UGC/comments with zero Report/Block controls or rate limits (overrun by spam bots within hours!); firing OS push-notification prompts on first launch; jumping feed scroll position automatically on live WebSocket updates while the user is reading; deleting abuse evidence when a perpetrator deletes their own post (breaks moderation & legal audits!); letting blocked users still view posts via direct URL, search, or quote-reply; uploading raw user contact lists without explicit informed consent; hiding account deletion or notification opt-outs.
- **Multi-agent guidance**: Whenever an agent builds any UGC, comment, profile, or messaging feature, mandate strict XSS output sanitization, new-account rate limits, Block/Mute/Report data models with immutable snapshots, and explicit audience visibility indicators.
- **Compatible approaches**: Pair with [Mobile, Android, and iOS](../platforms/mobile-android-and-ios.md), [Privacy Engineering, GDPR, and LGPD](../security/privacy-lgpd-and-gdpr.md), and [Microcopy and Deceptive Patterns](../ux/microcopy-and-deceptive-patterns.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: For consumer apps: value-before-signup + 3–5 bottom mobile tabs + contextual permission prompts + granular notification settings. For early communities: consider curated/moderated comments or third-party community forums before building a full custom social graph + 24/7 moderation stack.
- **Migration path**: Read/browse consumer app -> opt-in accounts & personal bookmarks -> scoped UGC with rate limits + Block/Mute/Report + moderation queue -> full real-time social graph only with dedicated Trust & Safety capacity.
- **Validation checklist**:
  - [ ] First-time mobile users experience core value before mandatory signup and without launch permission spam.
  - [ ] Every UGC/social surface ships with Block, Mute, Report (immutable snapshot), new-account rate limits, and strict XSS/upload sanitization.
  - [ ] Privacy defaults are conservative, audience visibility is explicit on every composer, and feeds support non-jumping updates + cursor pagination.
  - [ ] Account export, deletion, and notification opt-out work effortlessly without deceptive friction.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://eur-lex.europa.eu/eli/reg/2022/2065/oj | European Parliament & Council | Regulation (EU) 2022/2065 — Digital Services Act (Notice-and-Action, Transparency & Non-Algorithmic Feeds) | 2026-12-21 | Platform safety, reporting/redress transparency, deceptive-design bans, and chronological feed options |
| https://www.nngroup.com/articles/mobile-app-onboarding/ | Nielsen Norman Group (NN/g) | Mobile-App Onboarding & Contextual Permission Requests (current) | 2026-12-21 | Avoiding upfront tutorial carousels, value-before-login, and contextual OS permission prompts |
| https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html | OWASP Foundation | OWASP XSS Prevention & UGC Sanitization (current) | 2026-12-21 | Preventing stored XSS across comments, profiles, bios, and rich user-generated text |
