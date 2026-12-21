---
id: knowledge.languages.c
title: "Modern C (C23) and C++ (C++23 / C++26): RAII, Memory-Safety Hardening, and Sanitizers"
kind: knowledge
domain: languages
status: active
version: 0.1.0
aliases: [c, c23, cpp, c-plus-plus, cpp23, cpp26, raii, sanitizers, cmake, knowledge.languages.cpp]
covers: [knowledge.languages.c, knowledge.languages.cpp]
tags: [languages, c, cpp, systems, embedded, dsp, security]
depends_on: [core.quality-policy, core.security-policy]
related: [knowledge.languages.rust, knowledge.architecture.state-machines, knowledge.security.threat-modeling]
sources: ["https://isocpp.org/std/status", "https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines", "https://www.open-std.org/jtc1/sc22/wg14/", "https://clang.llvm.org/docs/AddressSanitizer.html", "https://herbsutter.com/category/c/"]
updated: 2026-12-21
---

# Modern C (C23) and C++ (C++23 / C++26): RAII, Memory-Safety Hardening, and Sanitizers

## Problem, Applicability, and Counterexamples

Maintains and develops high-performance native engines, OS/embedded firmware, real-time audio DSP, and C-ABI shared libraries safely—aggressively eliminating the Undefined Behavior (UB) and memory-corruption bugs that plague legacy C/C++ codebases.

**When to use**: Existing C/C++ codebases, real-time audio plugins/DSP (JUCE/CLAP/VST3), game engines (Unreal), GPU/CUDA/SIMD kernels, microcontroller firmware, OS kernels, and stable cross-language C FFI boundaries.

**When to avoid / Counterexamples**:
- **For greenfield internet-facing parsers, network services, or security-sensitive systems components**, strongly prefer memory-safe [Rust](./rust.md) or [Go](./go.md) per CISA/NSA/NIST memory-safety roadmaps—avoid introducing new manual-memory-management attack surface unless existing C/C++ SDK/hardware constraints require it!

## Mechanism and Worked Example

### Modern C (ISO C23): Minimal ABI, Explicit Bounds, and Hardening
**Verified standard baseline**: **ISO/IEC 9899:2024 (C23)**—modernizes C with true keywords (`bool`, `true`, `false`, `nullptr`, `constexpr`, `typeof`), `#embed` binary resource inclusion, `<stdbit.h>`, checked integer overflow macros (`<stdckdint.h>`), and fixed-width types (`<stdint.h>`).
- **Mandatory C safety invariants**:
  1. Pass **pointer + explicit length** together (`const uint8_t *buf, size_t len`) on every buffer API—never rely on unguarded NUL-terminated strings (`strcpy`, `strcat`, `sprintf`, `gets` are strictly banned; use bounded `snprintf` or explicit length-prefixed slices).
  2. Use `<stdckdint.h>` checked arithmetic before computing allocation sizes (`size_t bytes; if (ckd_mul(&bytes, count, elem_size)) return ERR_OVERFLOW;`)—signed integer overflow is Undefined Behavior in C!
  3. Initialize every stack variable, check every return code (`malloc`, `read`, `write`), and set freed pointers to `nullptr` inside clear single-exit `goto cleanup;` resource blocks.

### Modern C++ (C++23 / C++26): RAII, Value Semantics, and Core Guidelines
**Verified standard baseline (Dec 2026)**: **C++23 (ISO/IEC 14882:2024)** is the production modern baseline (`std::expected`, `std::span`, `std::mdspan`, `std::print`, `std::string_view`, `std::ranges`, `deducing this`), while **C++26** is a draft that has not been published as an ISO standard: its first DIS ballot did not pass, the committee resolved the comments in November 2026, and a second ballot follows. Treat its features as compiler extensions until the standard and your toolchain both ship them (Contracts, Compile-time Reflection, `<debugging>`, hardened standard library preconditions, `std::execution`).
- **Mandatory Modern C++ Core Guidelines**:
  1. **RAII & Zero Raw Owning `new`/`delete`**: Own heap memory exclusively via `std::unique_ptr` (default) or `std::shared_ptr` (shared ownership only) and standard containers (`std::vector`, `std::string`); use **non-owning views** (`std::span<const T>`, `std::string_view`) instead of raw `(T*, size_t)` pairs!
  2. **Compile-time & runtime hardening**: Compile with `-Wall -Wextra -Wpedantic -Wconversion -Werror` (or `/W4 /WX`), enable **hardened standard library assertions** (`_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_EXTENSIVE` / `_GLIBCXX_ASSERTIONS` so `vec[i]` bounds-checks in production!), stack protector (`-fstack-protector-strong`), `-D_FORTIFY_SOURCE=3`, and Control Flow Integrity where supported.
  3. **Real-time audio/DSP invariant**: Inside real-time audio callbacks, execute **zero heap allocations (`new`/`malloc`/`std::vector::push_back`)**, zero mutex locks, and zero syscalls—pre-allocate buffers and communicate via lock-free SPSC ring buffers.
  4. **Mandatory CI Sanitizers & Fuzzing**: Never ship C or C++ without running **ASan (AddressSanitizer)**, **UBSan (UndefinedBehaviorSanitizer)**, **TSan (ThreadSanitizer)**, `clang-tidy`, and **libFuzzer** on all parsers in CI!

**Worked Example (Modern C++23 `std::span` + `std::expected` zero-raw-pointer parser):**

```cpp
// Tested with g++ -std=c++23 — C++23 RAII, std::span bounds safety, std::expected error return
#include <cstdint>
#include <expected>
#include <span>

enum class ParseErr { TooShort, BadHeader };

struct FrameHeader { uint16_t type; uint16_t payload_len; };

std::expected<FrameHeader, ParseErr> parse_header(std::span<const uint8_t> buf) noexcept {
    if (buf.size() < 4) return std::unexpected(ParseErr::TooShort);
    if (buf[0] != 0xA5) return std::unexpected(ParseErr::BadHeader);
    uint16_t type = static_cast<uint16_t>(buf[1]);
    uint16_t len  = static_cast<uint16_t>((buf[2] << 8) | buf[3]);
    return FrameHeader{type, len};
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: High (CMake / Meson / Bazel + vcpkg/Conan package pinning, cross-platform compiler quirks across GCC/Clang/MSVC, sanitizer CI matrix, and manual security auditing).
- **Performance & scalability**: Unmatched direct hardware control (SIMD intrinsics, custom arenas, zero runtime overhead); memory-safety bugs remain the dominant cost driver when hardening and sanitizers are skipped.
- **Testing strategy**: Run separate CI test jobs under `-fsanitize=address,undefined` (ASan+UBSan) and `-fsanitize=thread` (TSan), enforce `clang-tidy` (`bugprone-*`, `cppcoreguidelines-*`, `cert-*`), and fuzz every untrusted input parser with `libFuzzer`.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Writing C-with-classes using raw `new`/`delete` and unguarded `memcpy`; dangling `std::string_view` / `std::span` references outliving temporary `std::string` objects; ignoring `-Wconversion` / signed-to-unsigned wraparound; skipping hardened stdlib bounds checks in release builds; omitting ASan/UBSan/TSan from CI; calling `malloc` or locking a mutex on a real-time audio/DSP thread; rolling legacy C99 unsafe string functions (`strcpy`/`sprintf`).
- **Multi-agent guidance**: Treat any agent-written C/C++ touching untrusted bytes as high-risk—require `std::span`/bounded lengths, `<stdckdint.h>` overflow checks, `clang-tidy`, and ASan+UBSan CI verification before approval.
- **Compatible approaches**: Pair with [Rust](./rust.md) (incrementally replacing risky parsers via `cxx`/C ABI) and [Data-Oriented Design](../architecture/state-machines-and-data-oriented.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Choose **Rust** for greenfield memory-safe systems/DSP/CLI work; when C or C++ is required by hardware/SDKs, target **C23** or **C++23** with **CMake + Ninja + vcpkg/Conan**, hardened stdlib bounds checks, and mandatory ASan/UBSan/TSan CI.
- **Migration path**: Legacy C/C++11 -> enable warnings + ASan/UBSan + hardened stdlib -> replace raw buffers with `std::span` / `std::unique_ptr` -> isolate untrusted parsers in Rust or sandboxed processes.
- **Validation checklist**:
  - [ ] Targets C23 or C++23+ with zero raw owning `new`/`delete` and zero banned C string functions (`strcpy`/`sprintf`/`gets`).
  - [ ] Hardened standard library bounds checks (`_LIBCPP_HARDENING_MODE` / `_GLIBCXX_ASSERTIONS`) enabled in production builds.
  - [ ] CI runs ASan + UBSan, TSan, and `clang-tidy` with warnings treated as errors.
  - [ ] Untrusted input parsers are fuzz-tested continuously (`libFuzzer`).

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://isocpp.org/std/status | Standard C++ Foundation (ISO/IEC JTC1/SC22/WG21) | ISO C++ Standard Status (C++23 published; C++26 in ballot) | 2026-12-21 | C++23 production baseline and C++26 standardization progress |
| https://herbsutter.com/category/c/ | Herb Sutter | Trip report, November 2026 ISO C++ meeting | 2026-12-21 | First C++26 DIS ballot did not pass; comments resolved and second ballot planned; contracts retained |
| https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines | Bjarne Stroustrup & Herb Sutter | C++ Core Guidelines (current) | 2026-12-21 | RAII ownership, std::span/string_view safety, and eliminating legacy memory bugs |
| https://www.open-std.org/jtc1/sc22/wg14/ | ISO/IEC JTC1/SC22/WG14 | ISO/IEC 9899:2024 (C23 Standard) | 2026-12-21 | C23 nullptr, constexpr, typeof, #embed, and <stdckdint.h> checked arithmetic |
| https://clang.llvm.org/docs/AddressSanitizer.html | LLVM / Clang Project | AddressSanitizer, UBSan & Libc++ Hardening Documentation (current) | 2026-12-21 | Automated memory-error, UB detection, and production bounds-checking modes |
