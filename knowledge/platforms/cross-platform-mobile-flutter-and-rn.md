---
id: knowledge.platforms.flutter
title: "Cross-Platform Mobile Frameworks: Flutter (3.44–3.47) and React Native (0.89)"
kind: knowledge
domain: platforms
status: active
version: 0.1.0
aliases: [knowledge.platforms.flutter--flutter, flutter-3-47, impeller, react-native, react-native-0-89, expo, cross-platform-mobile, knowledge.platforms.react-native]
covers: [knowledge.platforms.flutter, knowledge.platforms.react-native]
tags: [platforms, flutter, react-native, mobile, cross-platform]
depends_on: [knowledge.platforms.mobile]
related: [knowledge.languages.swift, knowledge.languages.typescript, knowledge.security.cis]
sources: ["https://flutter.dev/blog/whats-new-in-flutter-3-44", "https://reactnative.dev/blog/2026/12/09/react-native-0.89", "https://docs.expo.dev/workflow/continuous-native-generation/"]
updated: 2026-12-21
---

# Cross-Platform Mobile Frameworks: Flutter (3.44–3.47) and React Native (0.89)

## Problem, Applicability, and Counterexamples

Enables a single engineering team to ship iOS and Android apps (and optionally desktop/web) from one shared codebase—avoiding duplicate feature development while navigating native-bridge maintenance, rendering trade-offs, and OS upgrade lag.

**When to use**: Small-to-medium teams shipping simultaneous iOS + Android products with 80%+ shared UI/business logic, consistent branded designs (Flutter), or existing React/TypeScript web teams leveraging shared TS libraries (React Native).

**When to avoid / Counterexamples**:
- **Do NOT choose Flutter Web for public SEO-driven marketing/content/e-commerce sites**—canvas-rendered web apps hurt SEO crawlability, initial bundle download size, native browser autofill, and DOM accessibility compared to standard HTML/CSS/TypeScript!
- Apps whose core value is ultra-deep OS-native extensions (complex iOS Live Activities, Apple Watch/CarPlay/visionOS-first, low-level custom camera/audio DSP pipelines) often fight cross-platform abstractions harder than writing thin native apps (or KMP shared core + native UI).

## Mechanism and Worked Example

### Flutter (3.44–3.47): Impeller Rendering, Dart AOT, and Multi-Platform Reach
**Verified baseline (Dec 2026)**: **Flutter 3.47** (late 2026 — modular standalone UI packages & **Impeller on Desktop**, following **Flutter 3.44** May 2026 which made **Swift Package Manager the default for iOS/macOS**, shipped **Hybrid Composition++** on Android, improved Vulkan Impeller support, and added iOS accessibility preference hooks).
- **Architecture**: Compiles **Dart 3.14** AOT directly to ARM64/x64 machine code and renders every pixel through its own GPU engine (**Impeller** over Metal/Vulkan—precompiled shaders eliminating legacy Skia first-frame shader-compilation jank!).
- **Strengths**: Pixel-identical custom UI across iOS/Android/Desktop, smooth 60/120 fps animations, mature built-in widget/testing/DevTools ecosystem, zero JS-to-native bridge serialization overhead, and direct C/Rust FFI (`dart:ffi` / `flutter_rust_bridge`) for native performance cores.
- **Constraints**: Larger base binary (~6–12 MB floor); native OS visual conventions (Cupertino/Material updates) must be tracked by framework packages rather than inherited automatically from OS UIKit/Views; CPU-heavy parsing still must move off the main UI isolate (`Isolate.run`).

### React Native (0.89): New Architecture (JSI/Fabric), TypeScript, and Expo
**Verified baseline (Dec 2026)**: **React Native 0.89** (released December 9, 2026 — **Swift Package Manager default for new projects**, modern foldables/form-factor support, running on the unified **New Architecture**: **Hermes** JS engine, synchronous C++ **JSI** replacing the legacy async JSON bridge, **Fabric** native renderer, and **TurboModules**).
- **Architecture**: Drives **genuine native OS UI views** (`UIView` / `android.view.View`) from **TypeScript + React**—meaning native text selection, platform accessibility semantics, and native navigation feel authentic out of the box.
- **Expo workflow (recommended default for most React Native teams)**: Use **Expo** with **Continuous Native Generation (CNG / Prebuild)** and **Development Builds** (`eas build` or local `expo run:ios/android`) so native `ios/` and `android/` folders regenerate deterministically from config plugins without hand-hacking brittle Xcode/Gradle diffs! Note: Over-the-Air (OTA) JS updates (`EAS Update`) are strictly limited to non-native JS/asset fixes—**never bypass Apple/Google store review policies** by altering core app purpose or shipping native binary changes via OTA!

### Objective Selection Matrix
| Decision Axis | Choose Flutter (3.44–3.47) | Choose React Native (0.89 + Expo) | Choose Native / KMP |
|---|---|---|---|
| Existing team skills | Dart/Java/C#/Kotlin or greenfield | Strong React + TypeScript web team | Dedicated Swift + Kotlin engineers |
| UI philosophy | Brand-custom, graphics/animation-heavy, identical across OSes | Native OS controls + shared TS business/validation logic with web | Maximum platform-native feel & day-0 OS APIs |
| Multi-target scope | iOS + Android + Desktop (Impeller) | iOS + Android (+ shared TS packages with web) | Platform-specific depth (watchOS, CarPlay, heavy BLE/audio) |
| Native interop | Platform Channels + `dart:ffi` | TurboModules (JSI) + Nitro/Expo Modules | Direct 1st-party SDKs (zero wrapper lag) |

**Worked Example (unexecuted cross-platform boundary isolation layout):**

```text
# Unexecuted project layout — keeping domain logic independent of Flutter/RN UI widgets
src/
  domain/             # Pure Dart or TypeScript models, state reducers, validation (100% unit-tested)
  services/           # Offline SQLite store, API client, Keystore/Keychain auth adapter
  native_bridges/     # Narrow isolated wrappers for BLE, USB/MIDI, biometrics, file picker
  ui/                 # Thin declarative screens subscribing to ViewModels / stores
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Significantly lower than dual native teams (~1.2x–1.4x single-platform cost instead of 2x); ongoing maintenance centers on **third-party native plugin churn** during annual Android API 36+ and Xcode 26/27 upgrades—minimize dependency count and prefer first-party/actively maintained plugins!
- **Performance & scalability**: Both Flutter (Impeller AOT) and React Native 0.89 (Hermes + Fabric/JSI) achieve smooth 60/120 fps for typical business/consumer apps; profile real mid-range Android devices early using Flutter DevTools or React Native DevTools / Perfetto.
- **Testing strategy**: Unit-test pure domain/state logic (`dart test` / `vitest`), run fast widget/component tests (`flutter test` / React Native Testing Library), and automate critical E2E flows via **Maestro** or Patrol/Detox on real CI emulators/devices.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Installing 35 unmaintained community plugins (breaks every Xcode/Gradle annual upgrade!); ignoring platform conventions (shipping an iOS back-button layout verbatim on Android or ignoring system back gestures); rendering huge lists without virtualization (`Column` + `.map()` instead of `ListView.builder` / `FlashList`); leaking secrets inside bundled JS/Dart code (trivially decompiled—always enforce secrets & authz server-side!); using Flutter Web for SEO landing pages; treating RN OTA updates as a license to skip native CI testing.
- **Multi-agent guidance**: Keep native plugin boundaries wrapped behind thin internal interfaces (`src/native_bridges/`) so agents can test domain/UI flows cleanly without native hardware mocks, and verify both `ios` (SPM) and `android` (API 36) builds in CI.
- **Compatible approaches**: Pair with [Mobile, Android, and iOS](./mobile-android-and-ios.md), [Swift and Dart](../languages/swift-and-dart.md), and [TypeScript](../languages/typescript.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: **React Native 0.89 + Expo (CNG)** for TypeScript/React teams; **Flutter 3.47** for custom branded UIs or teams targeting mobile + desktop from one UI codebase; **Kotlin Multiplatform (KMP)** when you want 100% native SwiftUI + Compose UIs sharing only business/network/SQLite code.
- **Migration path**: Single cross-platform app with thin native plugin wrappers -> drop to native modules (Swift/Kotlin/Rust FFI) only for the 1–2 performance/hardware screens that genuinely need it.
- **Validation checklist**:
  - [ ] Framework choice aligns with team language expertise, UI fidelity goals, and native plugin availability.
  - [ ] Third-party native plugins are minimal, actively maintained, and compatible with SPM (iOS) and API 36 (Android).
  - [ ] Large lists use virtualized builders (`ListView.builder` / `FlashList`); heavy CPU runs off the UI thread.
  - [ ] Secrets are never embedded in client bundles; OWASP MASVS `L1` + `P` checks pass.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://flutter.dev/blog/whats-new-in-flutter-3-44 | Google Flutter Team | What's New in Flutter 3.44 (May 20, 2026) & Flutter 3.47 Announcement | 2026-12-21 | Swift Package Manager iOS/macOS default, Hybrid Composition++, Impeller Vulkan/Desktop, and modular UI packages |
| https://reactnative.dev/blog/2026/12/09/react-native-0.89 | Meta React Native Team | React Native 0.89 Release (Dec 9, 2026) | 2026-12-21 | Swift Package Manager default for new projects, New Architecture (JSI/Fabric), and modern form-factor support |
| https://docs.expo.dev/workflow/continuous-native-generation/ | Expo | Continuous Native Generation (CNG) & EAS Documentation (current) | 2026-12-21 | Reproducible managed native project generation and OTA update policy boundaries |
