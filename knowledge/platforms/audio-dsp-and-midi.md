---
id: knowledge.platforms.audio
title: "Real-Time Audio, Digital Signal Processing (DSP), Plugin ABIs (CLAP/VST3/AU), and MIDI 1.0/2.0"
kind: knowledge
domain: platforms
status: active
version: 0.1.0
aliases: [audio, real-time-audio, dsp, clap, vst3, juce, midi, midi-2, ump, sysex, knowledge.platforms.dsp, knowledge.platforms.midi]
covers: [knowledge.platforms.audio, knowledge.platforms.dsp, knowledge.platforms.midi]
tags: [platforms, audio, dsp, midi, real-time, music]
depends_on: [core.quality-policy, knowledge.architecture.state-machines]
related: [knowledge.languages.c, knowledge.languages.rust, knowledge.platforms.embedded, knowledge.platforms.desktop]
sources: ["https://www.rossbencina.com/code/real-time-audio-programming-101-time-waits-for-nothing", "https://cleveraudio.org/", "https://midi.org/midi-2-0", "https://www.w3.org/TR/webaudio-1.1/"]
updated: 2026-12-21
---

# Real-Time Audio, Digital Signal Processing (DSP), Plugin ABIs (CLAP/VST3/AU), and MIDI 1.0/2.0

## Problem, Applicability, and Counterexamples

Builds glitch-free, low-latency audio apps, guitar/synth processors, DAW plugins, and MIDI hardware controllers—preventing audible dropouts (xruns), zipper noise, priority-inversion deadlocks, and flaky cross-OS MIDI/SysEx disconnects.

**When to use**: Pro-audio software, DAW plugins (CLAP/VST3/AU), hardware multi-effects companion apps (MIDI/SysEx preset editors), Web Audio synthesizers (`AudioWorklet`), and embedded DSP firmware.

**When to avoid / Counterexamples**:
- Simple notification beeps or background MP3 playback in a CRUD app should use high-level OS media players (`HTMLAudioElement`, `AVAudioPlayer`, `ExoPlayer`)—never engineer a custom low-latency lock-free audio engine for simple file playback!
- **Never run real-time audio callbacks in garbage-collected runtimes (Java/JS/Go/Python)** on native desktop audio threads unless strictly isolated to native C++/Rust/Wasm `AudioWorklet` DSP modules—a single 15 ms GC pause causes audible clicks/dropouts!

## Mechanism and Worked Example

### OS Audio Backends, Sample Rates, Buffer Latency, and Plugin Formats
- **Latency math (fundamental constraint)**: At sample rate $f_s = 48\text{ kHz}$ and buffer size $B = 128$ samples, one audio callback deadline is strictly:
  $$T_{\text{deadline}} = \frac{128}{48000} \approx 2.67\text{ ms}$$
  Round-trip latency (ADC + input buffer + DSP + output buffer + DAC) must stay under **~10–12 ms** for live guitar/instrument monitoring to feel immediate! Always support dynamic sample rates (`44.1 / 48 / 88.2 / 96 kHz`) and dynamic buffer sizes (never hardcode `44100` or `512`!).
- **Native OS Audio Backends**:
  - **macOS / iOS**: Core Audio (native ultra-low latency, aggregate devices).
  - **Windows**: **WASAPI Exclusive** (built-in low latency) and **ASIO** (pro audio interfaces; proprietary license considerations).
  - **Linux**: **PipeWire** (modern unified replacement unifying PulseAudio + JACK low-latency routing cleanly) and raw **ALSA**.
  - **Android**: **AAudio / Oboe** (C++ wrapper avoiding legacy Java audio latency spikes).
  - **Web**: **Web Audio API `AudioWorklet`** (runs on dedicated high-priority thread—never deprecated `ScriptProcessorNode`!).
- **Audio Plugin Standards**:
  - **CLAP (Clever Audio Plugin — MIT License)**: Modern C-only ABI with collaborative host-plugin multicore thread pools, polyphonic per-note modulation (MIDI 2.0 native), fast metadata scanning, and zero proprietary licensing friction (`u-he`, Bitwig, REAPER, FL Studio, `nih-plug` in Rust, JUCE wrappers).
  - **VST3 (Steinberg)** & **Audio Units / AUv3 (Apple)**: Still required for broad DAW market coverage (Cubase, Logic Pro, Ableton, GarageBand)—target **JUCE (C++)** or **`nih-plug` (Rust)** / **`clap-wrapper`** to build CLAP + VST3 + AU from one DSP core!

### Real-Time DSP Safety Invariants (Lock-Free, Zero-Alloc, Smoothing)
The audio callback runs on a **hard real-time OS thread**; violating *any* rule below causes priority inversion and audible clicks/dropouts (Ross Bencina's *Real-Time Audio Programming 101*):
1. **ZERO heap allocations or frees**: No `new`, `delete`, `malloc`, `free`, `std::vector::push_back`, `std::string`, or `Vec::push` on the audio thread—pre-allocate all delay lines, FFT buffers, and impulse-response partitions during `prepareToPlay()`!
2. **ZERO blocking locks or syscalls**: No `std::mutex`, file I/O, logging (`printf`/`println!`), network calls, or `sleep()`! Pass parameter changes, presets, and waveform meter data between the UI thread and audio thread exclusively via **lock-free atomics** (`std::atomic<float>` with `memory_order_relaxed`) or a **wait-free Single-Producer Single-Consumer (SPSC) Ring Buffer**.
3. **Parameter smoothing (Anti-zipper noise)**: Jumping a gain or filter cutoff knob instantaneously causes loud clicks; ramp smoothed parameters per sample (e.g., 5–20 ms linear or one-pole exponential smoother `y += coeff * (target - y)`).
4. **Denormal / NaN protection & safe output clamping**: Subnormal floating-point numbers decaying near zero in IIR/reverb tails trigger massive CPU microcode slowdowns (10x–100x CPU spikes!)—enable hardware **FTZ/DAZ** (Flush-To-Zero / Denormals-Are-Zero) flags per callback and guard feedback loops against `NaN`/`Inf` blow-ups (hard safety clip/mute before speakers!).

### MIDI 1.0 vs. MIDI 2.0 (UMP), SysEx Framing, and Cross-OS Hardware Quirks
- **MIDI 1.0**: Legacy 7-bit (`0–127`) Channel Voice messages (`Note On/Off`, `CC`, `Program Change`) plus arbitrary-length **SysEx (`0xF0 ... 0xF7`)** used extensively by hardware multi-effects pedals, synths, and patch librarians to read/write presets, firmware, and DSP block parameters.
- **MIDI 2.0 & Universal MIDI Packets (UMP)**: 32/64/128-bit word-aligned packets delivering **16-bit velocity / 32-bit CC resolution**, per-note controllers, jitter-reduction timestamps, and **MIDI-CI** (bidirectional device discovery, Profiles, and **Property Exchange** JSON metadata) while remaining backward-compatible with MIDI 1.0 over UMP! Supported natively in macOS CoreMIDI, Linux ALSA/PipeWire, **Windows MIDI Services** (modern multi-client Windows MIDI 2.0 API replacing legacy single-client WinMM!), and modern JUCE / `midir` ecosystems.
- **Critical real-world hardware companion pitfalls**:
  1. **Exclusive port locking**: Legacy Windows WinMM MIDI and **Android MIDI output** enforce exclusive single-app locks—handle `port busy` gracefully and always close ports cleanly on exit/suspend!
  2. **SysEx chunking & pacing**: Many microcontrollers inside guitar pedals/synths have tiny 64–256 byte USB-MIDI receive FIFOs—pace large SysEx preset dumps (small chunks + inter-packet delay or ACK handshake) and verify checksums before committing presets to flash!
  3. **Hot-plug & reconnect**: Users constantly unplug USB/MIDI cables mid-session; model connection state as a clean [Finite State Machine](../architecture/state-machines-and-data-oriented.md) (`Disconnected -> Scanning -> Handshaking -> Connected -> Reconnecting`) with zero crashes on abrupt disconnect!

**Worked Example (real-time-safe zero-alloc Rust DSP one-pole gain smoother):**

```rust
// Tested with rustc — Real-time-safe audio callback (zero alloc, zero lock, anti-zipper smoothing)
use std::sync::{atomic::{AtomicU32, Ordering}, Arc};

pub struct GainProcessor {
    target_bits: Arc<AtomicU32>, // The UI thread keeps a clone and stores f32::to_bits; read lock-free here
    current_gain: f32,
    coeff: f32,             // Computed in prepare(sample_rate)
}

impl GainProcessor {
    pub fn process_block(&mut self, samples: &mut [f32]) {
        let target = f32::from_bits(self.target_bits.load(Ordering::Relaxed));
        // clamp() keeps NaN, and one NaN target would leave current_gain NaN, and the output silent, forever.
        let target = if target.is_finite() { target.clamp(0.0, 2.0) } else { self.current_gain };
        for s in samples.iter_mut() {
            self.current_gain += self.coeff * (target - self.current_gain);
            let out = *s * self.current_gain;
            *s = if out.is_finite() { out.clamp(-1.0, 1.0) } else { 0.0 }; // Speaker NaN guard
        }
    }
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Medium–High (cross-OS audio/MIDI driver matrix, DAW host validation across Ableton/Logic/REAPER/Cubase, macOS hardened runtime audio entitlements + notarization).
- **Performance & scalability**: Real-time audio prioritizes **worst-case single-callback latency** over average throughput—one 5 ms allocation spike ruins a 0.2 ms average DSP engine!
- **Testing strategy**: Run offline deterministic bit-exact / impulse-response DSP unit tests across multiple sample rates (`44.1 / 48 / 96 kHz`) and odd buffer sizes (`1`, `37`, `128`, `1024`), verify zero real-time allocations via malloc-trap tests (`rtsan` / `assert_no_alloc`), validate plugins with **`pluginval`** / **`clap-validator`**, and fuzz SysEx/MIDI parsers against truncated/corrupted hardware packets!

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Allocating memory, logging, or locking a `Mutex` inside the audio callback; hardcoding `44100 Hz` or `512`-sample block sizes (crashes hosts using odd/variable block sizes!); skipping parameter smoothing (zipper clicks); ignoring IIR filter denormals (sudden 100% CPU freeze during silence!); sending unpaced 10 KB SysEx blobs to hardware pedals with tiny USB buffers (silent dropped bytes); crashing when a USB MIDI cable is yanked mid-preset edit.
- **Multi-agent guidance**: Enforce strict separation between `dsp/` (pure `#![no_std]`-friendly zero-alloc C++/Rust, zero locks) and `ui/` / `transport/` (UI state, MIDI/USB I/O, preset serialization), and require `pluginval` / offline impulse tests + SysEx framing unit tests.
- **Compatible approaches**: Pair with [C and C++](../languages/c-and-cpp.md), [Rust](../languages/rust.md), [Desktop, Electron, and Tauri](./desktop-electron-and-tauri.md), and [Embedded, Hardware, Serial, and USB](./embedded-hardware-serial-and-usb.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: **Web Audio `AudioWorklet`** (with Rust->Wasm DSP if complex) for browser tools; **Rust (`nih-plug` / `cpal` / `midir`)** or **C++ (JUCE + CLAP)** for native pro-audio plugins and low-latency hardware companion tools.
- **Migration path**: Pure offline DSP math crate/library -> wrap in standalone audio/MIDI test harness -> expose as CLAP (+ VST3/AU via `clap-wrapper`/JUCE) or Tauri/native companion UI over lock-free SPSC queues.
- **Validation checklist**:
  - [ ] Audio callback performs zero heap allocations, zero blocking mutex locks, and zero I/O syscalls.
  - [ ] DSP handles arbitrary sample rates/block sizes, smooths parameter changes, flushes denormals, and guards outputs against `NaN`/`Inf`.
  - [ ] MIDI/SysEx transport handles chunk pacing, checksum validation, exclusive-port errors, and USB hot-plug reconnects cleanly.
  - [ ] Plugins pass `clap-validator` / `pluginval` and malloc-trap real-time tests.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.rossbencina.com/code/real-time-audio-programming-101-time-waits-for-nothing | Ross Bencina | Real-Time Audio Programming 101: Time Waits for Nothing (enduring canonical reference) | 2026-12-21 | Hard real-time audio thread invariants: zero allocations, zero locks, zero syscalls, and SPSC lock-free queues |
| https://cleveraudio.org/ | CLAP Audio Plugin Standard (u-he, Bitwig & Community) | CLAP (Clever Audio Plugin) Specification (MIT) | 2026-12-21 | MIT-licensed C ABI audio plugin standard with multicore thread-pool and MIDI 2.0 per-note modulation |
| https://midi.org/midi-2-0 | The MIDI Association | MIDI 2.0 & Universal MIDI Packet (UMP) Specifications (current) | 2026-12-21 | UMP high-resolution packets, MIDI-CI discovery, Property Exchange, and MIDI 1.0 compatibility |
| https://www.w3.org/TR/webaudio-1.1/ | W3C Audio Working Group | Web Audio API 1.1 & AudioWorklet Specification | 2026-12-21 | Dedicated high-priority AudioWorklet processing thread for browser audio/DSP |
