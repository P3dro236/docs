---
id: knowledge.languages.swift
title: "Client & Cross-Platform AOT Languages: Swift (6.3) and Dart (3.14)"
kind: knowledge
domain: languages
status: active
version: 0.1.0
aliases: [swift, swift-6, swift-6-3, swiftui, dart, dart-3-14, flutter, dart2wasm, knowledge.languages.dart]
covers: [knowledge.languages.swift, knowledge.languages.dart]
tags: [languages, swift, dart, mobile, desktop, cross-platform]
depends_on: [core.quality-policy]
related: [knowledge.languages.java, knowledge.architecture.mvc, knowledge.security.cis]
sources: ["https://www.swift.org/blog/swift-6.3-released/", "https://www.swift.org/blog/announcing-swift-6/", "https://dart.dev/resources/whats-new"]
updated: 2026-12-21
---

# Client & Cross-Platform AOT Languages: Swift (6.3) and Dart (3.14)

## Problem, Applicability, and Counterexamples

Guides modern AOT-compiled client language selection and idioms—**Swift** for Apple-first native apps (and expanding Linux/Android/Embedded targets) and **Dart** for single-codebase multi-platform UI apps via Flutter and WebAssembly.

**When to use**:
- **Swift**: iOS, iPadOS, macOS, watchOS, visionOS native applications (`SwiftUI`, Metal, Core ML, Core Audio), plus type-safe native libraries shared onto Linux/Android via Swift 6.3.
- **Dart**: Multi-platform mobile/desktop/web applications built with **Flutter** where one team ships consistent custom-rendered UIs across iOS, Android, desktop, and Wasm web from a single codebase.

**When to avoid / Counterexamples**:
- Do not pick Dart/Flutter solely for a content-heavy SEO website (Flutter web canvas rendering hurts SEO, initial payload size, and native DOM text/accessibility semantics compared to HTML/CSS/TypeScript!).
- Do not force Swift on an Android-only or Windows-first team lacking Apple ecosystem specialists.

## Mechanism and Worked Example

### Swift (6.3): Strict Data-Race Safety, Typed Throws, and Cross-Platform Reach
**Verified baseline (Dec 2026)**: **Swift 6.3** (released March 24, 2026; builds on Swift 6.0's compile-time data-race safety):
- **Key Swift 6 / 6.3 capabilities**:
  - **Compile-time Data-Race Safety (Swift 6 language mode)**: Enforces `Sendable` and actor isolation (`@MainActor`, `actor`) as compiler errors rather than subtle runtime race crashes!
  - **Typed Throws** (`func parse(...) throws(ParseError) -> Record`): Zero-overhead deterministic error typing ideal for libraries and Embedded Swift.
  - **Swift 6.3 ecosystem milestones**: `@c` / `@implementation` streamlined C interop, **official Swift SDK for Android** (graduated from nightly previews), Embedded Swift improvements, and **Swift Testing** (`@Test`, `#expect`, parameterized tests, warning issues, and `Test.cancel()`).
- **Idioms & memory safety**: Swift uses **Automatic Reference Counting (ARC)** rather than tracing GC—prevent memory leaks by explicitly breaking retain cycles in escaping closures and delegates using **`[weak self]`** (avoid `[unowned self]` unless lifetime outliving is mathematically guaranteed!). Prefer `struct` value types and protocols over class inheritance.

### Dart (3.14): 100% Sound Null Safety, Patterns, Flutter, and Wasm
**Verified baseline (Dec 2026)**: **Dart 3.14** (released November 11, 2026):
- **Key Dart 3 / 3.14 capabilities**:
  - **100% Sound Null Safety**: Non-nullable types are guaranteed non-null at runtime, enabling aggressive AOT compiler optimizations and eliminating null-pointer crashes.
  - **Records, Patterns, Sealed Classes, and Primary Constructors**: Exhaustive algebraic pattern matching over `sealed class` hierarchies cleanly models MVI/BLoC/Riverpod UI states without codegen boilerplate!
  - **Dual JIT + AOT & `dart2wasm`**: Sub-second stateful Hot Reload (JIT in dev) paired with compiled ARM64/x64 native binaries and **WebAssembly (`dart2wasm`)** + modern `dart:js_interop` / `package:web` (`dart:mirrors` and legacy `dart:html` deprecated).
- **Concurrency model**: Single-threaded event loop per **Isolate** (zero shared mutable memory -> zero classic data races!). Offload heavy JSON parsing, encryption, or image decoding onto background isolates (`Isolate.run(...)`) so UI rendering never drops 60/120 fps frames!

**Worked Example (unexecuted Swift 6.3 typed throws + Dart 3.14 sealed pattern matching):**

```swift
// Unexecuted example — Swift 6.3 typed throws & Sendable value struct
enum ParseError: Error { case emptyInput, negativeAmount }
struct Payment: Sendable { let cents: Int }

func parsePayment(_ rawCents: Int?) throws(ParseError) -> Payment {
    guard let cents = rawCents else { throw .emptyInput }
    guard cents >= 0 else { throw .negativeAmount }
    return Payment(cents: cents)
}
```

```dart
// Unexecuted example — Dart 3.14 sealed class + exhaustive switch expression
sealed class LoadState<T> {}
final class Loading<T> extends LoadState<T> {}
final class Ready<T> extends LoadState<T> { final T data; Ready(this.data); }
final class Failed<T> extends LoadState<T> { final String message; Failed(this.message); }

String describe<T>(LoadState<T> s) => switch (s) {
  Loading()          => 'Loading...',
  Ready(data: var d) => 'Loaded: $d',
  Failed(:var message) => 'Error: $message',
};
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low–Medium; Apple platforms still require macOS CI runners (higher GitHub Actions minute cost—see [CI/CD and GitHub Actions](../operations/ci-cd-and-github-actions.md)) for Xcode signing and App Store builds.
- **Performance & scalability**: Both compile AOT to native ARM64 machine code with crisp 60–120 fps responsiveness; monitor Swift ARC retain cycles via Xcode Instruments Leaks and Dart UI jank via Flutter DevTools frame timelines.
- **Testing strategy**: Swift Testing (`swift test`) + XCTest UI tests; Dart `dart analyze --fatal-infos` + `dart test` + Flutter widget/golden/integration tests (paired with OWASP MASVS security checks—see [CIS and MASVS Baselines](../security/cis-and-masvs-baselines.md)).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**:
  - *Swift*: Force-unwrapping optionals (`value!`) or `try!`; forgetting `[weak self]` in escaping closures/Combine/Task captures (silent memory leaks); silencing Swift 6 concurrency errors blindly with `@unchecked Sendable` instead of fixing actor isolation!
  - *Dart*: Force-unwrapping with `!` across dynamic JSON maps instead of typed parsing; running heavy synchronous parsing on the main UI isolate (frame drops/jank); ignoring `analysis_options.yaml` strict lints (`strict-casts`, `strict-raw-types`); importing deprecated `dart:html`/`dart:mirrors`.
- **Multi-agent guidance**: Enforce Swift 6 language mode (`StrictConcurrency`) and Dart `analysis_options.yaml` (`strict-casts: true`, `strict-inference: true`) in CI; reject any PR introducing force-unwrap `!` on network/external data.
- **Compatible approaches**: Pair with [UI Presentation Architectures](../architecture/ui-presentation-architectures.md) (`MVVM`/`MVI`) and `knowledge.platforms.ios` / `knowledge.platforms.flutter`.

## Simpler Alternatives and Migration Path

- **Minimal default**: **Swift 6.3 + SwiftUI** for Apple-only apps; **Kotlin 2.5 + Compose** for Android-only apps; **Dart 3.14 + Flutter** (or **KMP** with native UIs) when one team must ship iOS + Android simultaneously.
- **Migration path**: Swift 5 -> adopt Swift 6 strict concurrency module-by-module + Swift Testing; legacy Dart 2/3.0 -> run `dart migrate` / `dart fix` -> adopt sealed classes + `package:web` / `dart2wasm`.
- **Validation checklist**:
  - [ ] Swift targets Swift 6 strict data-race safety mode without unverified `@unchecked Sendable` or `!` unwraps.
  - [ ] Escaping Swift closures audit `[weak self]` to eliminate ARC retain cycles.
  - [ ] Dart enables strict analyzer options (`dart analyze`), uses `sealed` states, and offloads CPU work via `Isolate.run()`.
  - [ ] Mobile secrets use OS Keychain/Keystore per OWASP MASVS.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.swift.org/blog/swift-6.3-released/ | Swift.org (Apple & Open Source) | Swift 6.3 Release Announcement (March 24, 2026) | 2026-12-21 | Swift 6.3 C interop (@c), official Swift SDK for Android, Embedded Swift, and Swift Testing |
| https://www.swift.org/blog/announcing-swift-6/ | Swift.org | Announcing Swift 6 (Data-Race Safety & Typed Throws) | 2026-12-21 | Compile-time data-race safety mode, Sendable/actor isolation, and typed throws |
| https://dart.dev/resources/whats-new | Google Dart Team | Dart 3.14 Release & Documentation Updates (Nov 11, 2026) | 2026-12-21 | Dart 3.14 sound null safety, primary constructors, dart2wasm, dart:js_interop, and dart:mirrors deprecation |
