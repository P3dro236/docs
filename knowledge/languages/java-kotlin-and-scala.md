---
id: knowledge.languages.java
title: "JVM Languages: Java (25 LTS / 27), Kotlin (2.5), and Scala (3.9 LTS / 3.10)"
kind: knowledge
domain: languages
status: active
version: 0.1.0
aliases: [java, java-25-lts, java-27, jvm, kotlin, kotlin-2-5, kmp, scala, scala-3-9-lts, knowledge.languages.kotlin, knowledge.languages.scala]
covers: [knowledge.languages.java, knowledge.languages.kotlin, knowledge.languages.scala]
tags: [languages, java, kotlin, scala, jvm, backend, android]
depends_on: [core.quality-policy]
related: [knowledge.languages.csharp, knowledge.architecture.hexagonal, knowledge.operations.docker]
sources: ["https://openjdk.org/projects/jdk/27/", "https://kotlinlang.org/docs/whatsnew-eap.html", "https://www.scala-lang.org/news/3.9/", "https://www.oracle.com/news/announcement/oracle-releases-java-27-2026-09-15/"]
updated: 2026-12-21
---

# JVM Languages: Java (25 LTS / 27), Kotlin (2.5), and Scala (3.9 LTS / 3.10)

## Problem, Applicability, and Counterexamples

Selects and applies the right JVM language—ubiquitous enterprise **Java**, pragmatic null-safe **Kotlin**, or expressive functional **Scala**—leveraging the JVM's world-class JIT/GC/observability (JFR) ecosystem while avoiding legacy boilerplate, memory bloat, and unnecessary language-feature complexity.

**When to use**:
- **Java**: Enterprise backends, banking/fintech platforms, Spring Boot / Quarkus / Micronaut microservices, and large teams prioritizing universal hiring and decades-long backward compatibility.
- **Kotlin**: Official Android development (`Jetpack Compose`), modern JVM backends wanting concise compile-time null safety + structured Coroutines, and **Kotlin Multiplatform (KMP)** sharing domain/networking logic across Android/iOS/Desktop/Web.
- **Scala 3**: Big-data pipelines (Apache Spark/Flink), high-assurance strongly typed functional domain backends, and teams already fluent in algebraic/FP design.

**When to avoid / Counterexamples**:
- Tiny ephemeral CLI tools or ultra-low-RAM (< 64 MB) serverless functions where JVM cold-start/heap overhead hurts unless compiled with GraalVM Native Image (otherwise choose [Go](./go.md) or [Rust](./rust.md)).
- Do not adopt Scala 3 on a team without committed FP mentors—inconsistent mixing of OOP Java-style Scala and advanced tagless-final effect systems creates steep onboarding friction.

## Mechanism and Worked Example

### Java (25 LTS / 27): Modern Records, Virtual Threads, and JVM Efficiency
**Verified release baselines (Dec 2026)**:
- **Production LTS**: **Java 25 LTS** (`25.0.5.1`; free updates under Oracle NFTC through Sept 2028; Eclipse Temurin / Amazon Corretto / Azul Zulu OpenJDK builds for long-term vendor-neutral LTS).
- **Latest Feature Release**: **Java 27** (GA September 15, 2026; non-LTS through March 2027) finalizing **JEP 523** (G1 GC default in all environments), **JEP 534** (Compact Object Headers by default, cutting heap overhead significantly!), **JEP 527** (Post-Quantum Hybrid TLS 1.3 `X25519MLKEM768` by default), and **JEP 536** (JFR in-process data redaction), while Structured Concurrency (`JEP 533`) continues preview refinement.
- **Modern Java idioms (abandon Java 8 habits!)**: Use immutable **`record`** DTOs/Value Objects, **`sealed interface`** hierarchies + **exhaustive pattern-matching `switch`**, **`var`** for obvious locals, **`java.time`** (never legacy `java.util.Date`/`Calendar`), and **Virtual Threads** (Project Loom, standard since Java 21; monitor carrier-thread pinning—resolved for `synchronized` in Java 24+) for high-throughput blocking I/O without reactive callback spaghetti. Always configure explicit container memory limits (`-XX:MaxRAMPercentage=75.0`).

### Kotlin (2.5.0): Null Safety, Coroutines, KMP, and Stable Kotlin/Wasm
**Verified baseline (Dec 2026)**: **Kotlin 2.5.0** (released December 2, 2026; K2 compiler mature; **Kotlin/Wasm is now Stable** alongside mature Kotlin Multiplatform).
- **Idioms & safety**: Compile-time nullability (`String` vs. `String?`—ban `!!` non-null assertions in production code!), `data class` + `sealed interface` for algebraic state modeling, **Structured Concurrency via Coroutines** (`CoroutineScope`, `Flow`, `Dispatchers.IO`—never use `GlobalScope.launch` which leaks unscoped background jobs!), and seamless 100% Java interop (annotate Java APIs with JSpecify `@NullMarked` so Kotlin avoids unsafe platform types `String!`).

### Scala (3.9 LTS / 3.10): Algebraic Types, Functional Data, and Library Discipline
**Verified baselines (Dec 2026)**:
- **Scala 3.9 LTS** (released September 3, 2026 — **recommended default for libraries & stable production**: `VarHandle` lazy vals compatible with JDK 24+, **SIP-58 Named Tuples**, **SIP-62 Better Fors**, **SIP-52 `@publicInBinary`**, JUnit 5 in Scala CLI).
- **Scala 3.10.1** (Scala Next, Nov 11, 2026 — latest app features; note 3.3.9 is the older LTS line and 2.13.18 is legacy Scala 2).
- **Idioms**: Embrace Scala 3 `enum` ADTs, immutable collections, `given`/`using` contextual abstractions, and clean **Scala CLI / sbt 2.x** builds; avoid gratuitous macro magic and implicit-resolution puzzles ("direct-style" or one consistent effect stack across the repo).

**Worked Example (unexecuted Java 25 LTS sealed ADT + Kotlin 2.5 coroutine safety):**

```java
// Unexecuted example — Modern Java 25 LTS sealed hierarchy + record + exhaustive switch
public sealed interface PaymentResult permits PaymentResult.Paid, PaymentResult.Declined {
    record Paid(String receiptId, long amountCents) implements PaymentResult {}
    record Declined(String reasonCode) implements PaymentResult {}
}

public static String formatResult(PaymentResult res) {
    return switch (res) {
        case PaymentResult.Paid(var id, var cents) -> "Paid " + cents + " (" + id + ")";
        case PaymentResult.Declined(var code)      -> "Declined: " + code;
    };
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low–Medium for Java 25 LTS and Kotlin 2.5 (Gradle Kotlin DSL / Maven + IntelliJ/LSP + ArchUnit fitness tests); Medium–High for Scala 3 (compiler speed and library binary-compatibility coordination—stick to **Scala 3.9 LTS** for published libraries!).
- **Performance & scalability**: After warm-up, the HotSpot JIT + G1/ZGC delivers elite sustained throughput; Java 27's compact object headers and Java 25 Virtual Threads reduce memory and concurrency friction substantially. Use **Java Flight Recorder (JFR)** in production (< 1% overhead) for continuous profiling.
- **Testing strategy**: JUnit 5 + Testcontainers (real Postgres/Valkey containers) + ArchUnit architecture checks + SpotBugs/Error Prone (Java) / Detekt + ktlint (Kotlin) / `-Wunused` + `-Werror` (Scala).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Running legacy Java 8/11 on new projects; omitting container JVM heap caps (`MaxRAMPercentage` -> Kubernetes OOMKills!); using Kotlin `!!` or `GlobalScope.launch`; letting reflection-heavy frameworks hide circular DI graphs; using Scala 2 implicits or mixing two incompatible effect systems (`ZIO` + `Cats Effect`) inside one service; forgetting JSpecify nullness annotations at Java->Kotlin boundaries.
- **Multi-agent guidance**: Pin exact JDK major version (`25 LTS` recommended for production stability) and Gradle/Maven wrapper checksums in Git so agents never drift toolchain versions; enforce zero `!!` (Kotlin) and exhaustive sealed switches across all three languages.
- **Compatible approaches**: Pair with [Hexagonal and Onion Architecture](../architecture/hexagonal-and-onion.md), [PostgreSQL](../data/postgres.md) (jOOQ / JDBC / Exposed), and [Docker](../operations/docker-and-compose.md) (`jlink` custom minimal JRE images).

## Simpler Alternatives and Migration Path

- **Minimal default**: **Java 25 LTS** (Eclipse Temurin OpenJDK) for universal enterprise JVM backends; **Kotlin 2.5** for Android, KMP, or teams preferring concise null safety; **Scala 3.9 LTS** for Spark/data-intensive FP teams.
- **Migration path**: Legacy Java 11/17 -> upgrade directly to Java 25 LTS (records, sealed classes, virtual threads) -> optionally adopt Kotlin on new modules with 100% bytecode interop -> tune with JFR + `jlink` slim containers.
- **Validation checklist**:
  - [ ] Pinned to a supported LTS runtime (**Java 25 LTS** / **Scala 3.9 LTS** / **Kotlin 2.5.0**) with Gradle/Maven wrapper committed.
  - [ ] Containerized JVM sets explicit heap ratio (`-XX:MaxRAMPercentage`) and JFR observability.
  - [ ] Code uses immutable records/data classes, sealed hierarchies, and zero unsafe `!!` or `GlobalScope`.
  - [ ] Integration tests run against real Testcontainers dependencies.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://openjdk.org/projects/jdk/27/ | OpenJDK | JDK 27 project page | 2026-12-21 | JDK 27 schedule and JEP list |
| https://www.oracle.com/news/announcement/oracle-releases-java-27-2026-09-15/ | Oracle | Oracle Releases Java 27 (Sept 15, 2026) | 2026-12-21 | Java 27 general availability and JEPs 523, 527, 534, 536 |
| https://kotlinlang.org/docs/whatsnew-eap.html | JetBrains | Kotlin 2.5.0 Release (Dec 2, 2026) & K2 / Kotlin/Wasm Stable | 2026-12-21 | Kotlin 2.5.0 stability, K2 compiler, Kotlin/Wasm Stable, and Kotlin Multiplatform |
| https://www.scala-lang.org/news/3.9/ | Scala Center / VirtusLab | Scala 3.9 LTS (Sept 3, 2026) & Scala 3.10.1 (Nov 11, 2026) | 2026-12-21 | Scala 3.9 LTS for libraries, VarHandle JDK 24+ compatibility, Named Tuples, and Better Fors |
