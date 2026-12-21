---
id: knowledge.languages.typescript
title: "TypeScript (7.0 Native / 6.0): Strict Typing, Module Resolution, and Runtime Boundaries"
kind: knowledge
domain: languages
status: active
version: 0.1.0
aliases: [typescript, ts, tsgo, tsc, strict-typescript, discriminated-unions]
covers: [knowledge.languages.typescript]
tags: [languages, typescript, typing, web, backend]
depends_on: [core.quality-policy]
related: [knowledge.languages.javascript, knowledge.backend.pagination, knowledge.architecture.state-machines]
sources: ["https://devblogs.microsoft.com/typescript/", "https://devblogs.microsoft.com/typescript/announcing-typescript-6-0/", "https://www.typescriptlang.org/tsconfig/"]
updated: 2026-12-21
---

# TypeScript (7.0 Native / 6.0): Strict Typing, Module Resolution, and Runtime Boundaries

## Problem, Applicability, and Counterexamples

Eliminates entire classes of null-dereference, property-typo, and contract-drift bugs at compile time across full-stack web, Node.js, and tooling codebases—while remembering that TypeScript types are **erased at runtime** and therefore never replace boundary validation.

**When to use**: Default choice for virtually all medium-to-large JavaScript web frontends, full-stack monorepos, Node.js APIs, CLIs, and SDKs.

**When to avoid / Counterexamples**:
- Tiny one-off 20-line build scripts where JSDoc-typed `.mjs` runs directly with zero setup.
- CPU-heavy numerical kernels, low-latency audio DSP, or hard real-time embedded firmware (choose [Rust](./rust.md) or [C / C++](./c-and-cpp.md)).

## Mechanism and Worked Example

### TypeScript 7.0 / 6.0 Baseline, Strict Config, and Idioms
**Verified ecosystem baseline (Dec 2026)**:
- **TypeScript 7.0** (released October 20, 2026): Native Go-ported compiler (`tsgo` / `tsc`) delivering ~10x faster type-checking and IDE responsiveness across large monorepos.
- **TypeScript 6.0** (released March 23, 2026): Final JS-based bridge release aligned with 7.0 defaults (`strict: true` and `module: esnext` default; `classic` moduleResolution removed/deprecated in favor of `nodenext` or `bundler`; explicit `types` array recommended; built-in `Temporal` and `es2025` lib types). Use 6.0 as the stepping stone if legacy compiler API plugins are still migrating to 7.0.

#### Mandatory Strictness & Compiler Invariants
- Always enable `"strict": true`, `"noUncheckedIndexedAccess": true` (catches silent `arr[i]` / `dict[key]` `undefined` bugs!), `"exactOptionalPropertyTypes": true` (for clean domain DTOs), `"isolatedModules": true`, and `"erasableSyntaxOnly": true` (keeps code compatible with native Node.js type stripping and fast transpilers by avoiding legacy runtime `enum` / `namespace` / parameter-property emit!).
- **Module resolution rule**: Set `"moduleResolution": "nodenext"` for Node.js/libraries and `"bundler"` for Vite/Next.js frontend apps; never use legacy `"classic"` or `"node"` (Node10).
- **Idiomatic typing**:
  - Prefer **discriminated unions** (`type Result<T, E> = { ok: true; value: T } | { ok: false; error: E }`) + `satisfies` + `as const` objects over legacy `enum` and deep OOP inheritance.
  - Use **`unknown`** (never `any`) at untrusted I/O boundaries, narrowing strictly with **Zod / Valibot** parsers ([Error Contracts and Validation](../backend/error-contracts-validation-and-pagination.md)).
  - Use **branded types** (`type TenantId = string & { readonly __brand: "TenantId" }`) to prevent swapping `userId` and `tenantId` arguments accidentally!

**Worked Example (unexecuted strict `tsconfig.json` + branded-type exhaustive discriminated union):**

```json
{
  "_unexecuted_example": "Strict TypeScript 6.0/7.0 tsconfig for Node 26 LTS ESM",
  "compilerOptions": {
    "target": "es2025",
    "module": "nodenext",
    "moduleResolution": "nodenext",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "verbatimModuleSyntax": true,
    "erasableSyntaxOnly": true,
    "rootDir": "./src",
    "outDir": "./dist",
    "types": ["node"]
  }
}
```

```typescript
// Unexecuted example — exhaustive discriminated union with compile-time `never` check
type PaymentEvent =
  | { kind: "authorized"; amountCents: number }
  | { kind: "captured"; receiptId: string }
  | { kind: "failed"; reason: string };

export function describeEvent(ev: PaymentEvent): string {
  switch (ev.kind) {
    case "authorized": return `Authorized ${ev.amountCents}`;
    case "captured":   return `Captured ${ev.receiptId}`;
    case "failed":     return `Failed: ${ev.reason}`;
    default: {
      const _exhaustive: never = ev;
      throw new Error(`Unhandled variant: ${String(_exhaustive)}`);
    }
  }
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low; TypeScript 7.0 native compilation slashes CI typecheck times from minutes to seconds even on huge monorepos.
- **Performance & scalability**: Zero runtime overhead because types erase completely; overly complex recursive conditional/template-literal type gymnastics still hurt IDE autocomplete and readability—keep type signatures boring and clear!
- **Testing strategy**: Run `tsc --noEmit` (strict) + `eslint` / `oxlint` / `biome` + Vitest/Node test runner in CI; assert type contracts via `expectTypeOf` for published libraries.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Treating `as User` type assertions as runtime validation (unsafe cast—never validates incoming JSON!); scattering `any` or `@ts-ignore` to silence compiler errors; mixing ESM and CJS inconsistently without `"type": "module"` and `nodenext`; using legacy TypeScript `enum` instead of `as const` union literals (incompatible with erasable-syntax stripping); writing unreadable 60-line nested conditional types.
- **Multi-agent guidance**: Forbid agents from introducing `any`, `@ts-ignore`, `@ts-expect-error` without explanation, or `as unknown as T` casts; always run `tsc --noEmit` after every edit.
- **Compatible approaches**: Pair with [JavaScript (ES2026 / Node 26 LTS)](./javascript.md) and [Backend Validation](../backend/error-contracts-validation-and-pagination.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: TypeScript 7.0 (or 6.0 if legacy AST plugins require it) with `strict: true`, `noUncheckedIndexedAccess: true`, `erasableSyntaxOnly: true`, Biome/ESLint, and Zod at all I/O edges.
- **Migration path**: Plain JS -> enable `checkJs` + JSDoc -> rename hot modules `.ts` with `strict` enabled on new files -> clean TypeScript 6.0 deprecation warnings -> adopt native TypeScript 7.0.
- **Validation checklist**:
  - [ ] `strict: true` and `noUncheckedIndexedAccess: true` enabled with zero `any` escapes at boundaries.
  - [ ] External inputs are parsed at runtime (`unknown` -> Zod/Valibot), never cast with `as`.
  - [ ] Discriminated unions enforce exhaustive `never` checks; `erasableSyntaxOnly` avoids non-standard runtime emit.
  - [ ] `tsc --noEmit` passes cleanly in CI.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://devblogs.microsoft.com/typescript/ | Microsoft TypeScript Team | Announcing TypeScript 7.0 (Oct 20, 2026) | 2026-12-21 | Native Go-ported TypeScript 7.0 compiler delivering ~10x faster typechecking |
| https://devblogs.microsoft.com/typescript/announcing-typescript-6-0/ | Microsoft TypeScript Team | Announcing TypeScript 6.0 (March 23, 2026) | 2026-12-21 | Strict/esnext defaults, classic resolution deprecation, Temporal types, and 7.0 migration path |
| https://www.typescriptlang.org/tsconfig/ | Microsoft | TSConfig Reference Documentation (current) | 2026-12-21 | Strict flags, noUncheckedIndexedAccess, verbatimModuleSyntax, and erasableSyntaxOnly |
