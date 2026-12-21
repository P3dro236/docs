---
id: knowledge.ai.local-models
title: "Local Model Inference and Hardware Execution Across CPU, GPU, and NPU"
kind: knowledge
domain: ai
status: active
version: 0.1.0
aliases: [local-models, local-llm, quantization, gguf, safetensors, cpu-inference, gpu-vram, vllm, npu, onnx-runtime, knowledge.ai.cpu, knowledge.ai.gpu, knowledge.ai.npu]
covers: [knowledge.ai.local-models, knowledge.ai.cpu, knowledge.ai.gpu, knowledge.ai.npu]
tags: [ai, local-models, cpu, gpu, npu, hardware, inference]
depends_on: [core.security-policy, knowledge.ai.fallback]
related: [knowledge.ai.model-evaluation, knowledge.ai.caching, knowledge.security.supply-chain]
sources: ["https://vllm.ai/", "https://github.com/ggml-org/llama.cpp", "https://learn.microsoft.com/en-us/windows/ai/new-windows-ml/supported-execution-providers", "https://huggingface.co/docs/safetensors/index"]
updated: 2026-12-21
---

# Local Model Inference and Hardware Execution Across CPU, GPU, and NPU

## Problem, Applicability, and Counterexamples

Runs AI models locally or on self-hosted hardware for strict data locality (zero external egress), offline desktop/mobile capability, deterministic latency, or predictable zero-marginal-token cost—while avoiding VRAM OOM crashes, fragile hardware-driver lock-in, and unverified quantization degradation.

**When to use**: Offline/local-first desktop & mobile apps, air-gapped or highly regulated privacy environments, low-latency embeddings/ASR/classifiers, or high-utilization self-hosted workloads (> 40–60% sustained GPU occupancy) where owning/renting fixed GPUs beats per-token API spend.

**When to avoid / Counterexamples**:
- **Do not self-host dedicated cloud GPUs for spiky low-utilization traffic**—an idle GPU server costs hundreds to thousands of dollars per month while pay-per-token cloud APIs cost pennies at low volume!
- Do not expect a 4-bit quantized 7B local model on a laptop to match frontier reasoning on multi-file architectural synthesis; measure capability gaps honestly on your eval suite.

## Mechanism and Worked Example

### Local Model Serving, Quantization, and Weight Safety
LLM inference splits into two hardware-distinct phases:
- **Prefill (prompt processing)**: **Compute-bound** (scales with TFLOPS / matrix cores; long prompts benefit enormously from GPUs and KV prefix caching).
- **Decode (token-by-token generation)**: **Memory-bandwidth-bound** (each generated token streams all active model weights from memory -> theoretical max `tokens/s ≈ memory_bandwidth_GBps / active_weights_GB`!).
- **Quantization**: Compressing weights from FP16/BF16 (16-bit) to **FP8**, **AWQ/GPTQ 4-bit**, or **GGUF `Q4_K_M` / `Q8_0`** shrinks memory footprint 2x–4x and accelerates decode proportionally. **Critical rule**: Always re-run your structured-output and tool-calling eval suite after quantizing—aggressive 2–3 bit quantization frequently breaks JSON adherence and subtle reasoning!
- **Weight security (supply-chain invariant)**: Load weights exclusively in safe non-executable tensor formats (**SafeTensors** or verified **GGUF** with SHA-256 checksums)—**never load untrusted PyTorch `.pt`/`.bin` pickle checkpoints** (Python `pickle` executes arbitrary code on `torch.load`!).
- **Standard local serving APIs**: Expose an OpenAI-compatible HTTP endpoint (`llama.cpp` `llama-server`, **vLLM `v0.35.0+`**, `Ollama`, or embedded `ONNX Runtime`) so your application connects through the exact same [Provider Adapter](./provider-adapters-routing-and-fallback.md).

### CPU Inference (SIMD, Unified Memory, and Edge Fallbacks)
Executes ubiquitously without GPU driver dependencies via AVX-512/AMX (x86), ARM NEON/KleidiAI, and `XNNPACK` (`llama.cpp`, `ONNX Runtime`).
- **Best fit**: Small embedding models, voice activity/Whisper ASR, intent classifiers, rerankers, and 1B–8B quantized LLMs for single-user local apps.
- **Memory-bandwidth reality**: Standard dual-channel desktop DDR4/DDR5 (~40–80 GB/s) limits dense 8B Q4 (~5 GB) decode to ~8–15 tok/s, whereas high-bandwidth **unified memory** architectures (e.g., Apple Silicon 150–800 GB/s) run 8B–32B models interactively without a discrete GPU. Always ship CPU execution as the universal fallback provider.

### GPU Inference, VRAM Budgeting, and High-Throughput Serving (vLLM)
Discrete GPUs provide 5x–30x higher memory bandwidth (300–3,000+ GB/s) and tensor-core prefill acceleration:
- **VRAM budgeting invariant**: Size GPU memory explicitly *before* deployment:
  $$\text{VRAM}_{\text{GB}} \approx \frac{\text{Params} \times \text{Bits/Weight}}{8 \times 1024^3} + \text{KV\_Cache}(\text{ctx\_len}, \text{batch}, \text{GQA}) + \text{Runtime\_Buffer (1.2–2.0 GB)}$$
  Example: An 8B dense model at 4-bit (~4.5–5.0 GB weights) fits cleanly inside an **8 GB VRAM** GPU (e.g., RTX 3060 Ti) at moderate context (4k–8k tokens, single stream); spilling layers over PCIe into system RAM collapses decode throughput abruptly!
- **Multi-user server serving**: Use **vLLM** (`v0.35.0`, Dec 8, 2026; PyTorch Foundation; CUDA 13.x / ROCm 10.1 / CPU / Ascend) or SGLang with **PagedAttention** (eliminates KV-cache fragmentation), **continuous batching**, and prefix caching to serve dozens of concurrent users cleanly on one GPU pool.

### NPU Acceleration (Core ML, QNN, OpenVINO, Vitis AI, ONNX Runtime)
Dedicated laptop/mobile **Neural Processing Units** (Apple Neural Engine via Core ML, Qualcomm Hexagon via **QNN**, Intel NPU via **OpenVINO**, AMD Ryzen AI via **Vitis AI**) target **low-wattage, always-on** edge inference (embeddings, wake-word/ASR, vision, compact 1B–4B quantized models) without draining battery or starving the GPU.
- **Portability architecture (verified Dec 2026)**: Target **ONNX Runtime Execution Providers** (and **Windows ML 2.x** on Windows, where `DirectML` is now marked legacy in favor of vendor EPs `QNNExecutionProvider`, `OpenVINOExecutionProvider`, `VitisAIExecutionProvider`, `NvTensorRtRtxExecutionProvider`, `MIGraphXExecutionProvider`, plus `WebGPU` EP) with an **ordered priority fallback chain** ending in `CPUExecutionProvider`! Expect operator coverage and INT4/INT8 compilation quirks per NPU driver—benchmark actual wall-clock latency against GPU/CPU on target client hardware rather than assuming NPU is automatically faster.

**Worked Example (unexecuted VRAM budget calculator + ONNX Runtime prioritized NPU->GPU->CPU fallback in Python):**

```python
# Unexecuted example — VRAM budget check + portable ONNX Runtime EP priority fallback
def estimate_vram_gb(params_b: float, bits_per_weight: float, kv_cache_gb: float, buffer_gb: float = 1.5) -> float:
    weights_gb = (params_b * 1e9 * (bits_per_weight / 8.0)) / (1024 ** 3)
    return round(weights_gb + kv_cache_gb + buffer_gb, 2)

# Ordered hardware execution provider fallback (first available supported EP wins):
PREFERRED_EPS = [
    "QNNExecutionProvider",          # Qualcomm Hexagon NPU
    "OpenVINOExecutionProvider",     # Intel NPU / iGPU
    "CoreMLExecutionProvider",       # Apple Neural Engine / GPU
    "CUDAExecutionProvider",         # NVIDIA GPU
    "CPUExecutionProvider",          # Universal fallback
]
# session = ort.InferenceSession("model.onnx", providers=PREFERRED_EPS)
```

**Decision: does it still fit when the context grows?** KV-cache bytes per token are `2 * layers * kv_heads * head_dim * bytes_per_value`. For an 8B model with 32 layers, 8 KV heads, head size 128, and 16-bit values, that is 128 KiB per token and per concurrent stream. On an 8 GB device with 7.5 GiB usable, 4.9 bits per weight, and a 1 GiB runtime buffer (calculated, not measured):

| Context | Weights | KV cache | Buffer | Total | Fits 7.5 GiB |
|---:|---:|---:|---:|---:|---|
| 4,096 | 4.58 | 0.5 | 1.0 | 6.1 | Yes |
| 8,192 | 4.58 | 1.0 | 1.0 | 6.6 | Yes |
| 16,384 | 4.58 | 2.0 | 1.0 | 7.6 | No |
| 32,768 | 4.58 | 4.0 | 1.0 | 9.6 | No |

The limit is about 15,700 tokens for **one** stream, and two streams halve it. Set the server's context limit below that value and choose the fallback in advance, in this order: trim or summarize old turns, quantize the KV cache to 8 bits (about half the memory; re-run the quality evaluation), use a smaller model, or send the request to a remote provider **if the data may leave the device**. Do not let the operating system decide by swapping. Read the four parameters from the model's configuration file, and confirm the peak with the real runtime.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for single-user local runtimes (`llama.cpp`, `ONNX Runtime`); High for self-hosted production GPU clusters (driver/CUDA/ROCm upgrades, autoscaling cold-start delays for multi-GB weights, thermal/power budgets, and 24/7 GPU utilization economics).
- **Performance & scalability**: Measure **TTFT (prefill)**, **decode tok/s**, **peak VRAM**, and **battery/thermal draw** (on laptops/mobile) across representative prompt lengths rather than synthetic 10-token benchmarks.
- **Testing strategy**: Run your domain eval suite against every quantized artifact (`FP16` vs. `FP8` vs. `Q4_K_M`), test OOM guardrails at max configured context length, and test graceful CPU fallback when NPU/GPU drivers are absent.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Loading unverified `.pt`/`.bin` pickle weights (arbitrary code execution RCE!); sizing VRAM only for model weights while forgetting KV-cache growth at long contexts or high concurrency (instant OOM crash); spilling GPU layers unknowingly onto slow PCIe RAM; assuming every customer laptop has a compatible NPU driver without testing CPU fallback; self-hosting idle 24/7 GPUs for low-volume apps that cost $5/month on cloud APIs.
- **Multi-agent guidance**: Keep local inference behind the same `LlmPort` interface as cloud APIs, verify `safetensors`/`GGUF` format + SHA-256 checksums for every downloaded model, and never commit multi-GB model weights to Git!
- **Compatible approaches**: Pair with [Provider Adapters, Routing, and Fallback](./provider-adapters-routing-and-fallback.md), [Fine-Tuning](./fine-tuning.md), and [Supply Chain, SBOM, and NIST SSDF](../security/supply-chain-sbom-and-ssdf.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Cloud API for frontier reasoning + lightweight local CPU/ONNX or `llama.cpp` 4-bit model strictly for offline, ultra-low-latency, or zero-egress privacy tasks.
- **Migration path**: Cloud API -> hybrid local embeddings/small classifier (`ONNX Runtime` / `llama.cpp`) -> single-GPU local/VPS serving -> `vLLM` continuous-batching GPU cluster only when sustained utilization justifies fixed hardware cost.
- **Validation checklist**:
  - [ ] Model weights use SafeTensors or verified GGUF with pinned SHA-256 checksums (zero untrusted pickle).
  - [ ] Quantized checkpoints pass the domain golden eval suite (including structured output & tool calls).
  - [ ] VRAM budget accounts for weights + peak KV cache + runtime overhead without silent PCIe spilling.
  - [ ] Edge/client deployments declare an ordered NPU -> GPU -> CPU fallback chain tested on clean hosts.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://vllm.ai/ | vLLM Project (PyTorch Foundation) | vLLM v0.35.0 Release & PagedAttention Documentation (Dec 8, 2026) | 2026-12-21 | High-throughput GPU serving with PagedAttention, continuous batching, CUDA 13.x / ROCm 10.1 / CPU / Ascend |
| https://github.com/ggml-org/llama.cpp | llama.cpp Contributors | llama.cpp Documentation (current) | 2026-12-21 | GGUF quantization formats, CPU SIMD / GPU layer offloading, and OpenAI-compatible local serving |
| https://learn.microsoft.com/en-us/windows/ai/new-windows-ml/supported-execution-providers | Microsoft Learn | Windows ML 2.x & ONNX Runtime Execution Providers (Dec 8, 2026) | 2026-12-21 | NPU/GPU/CPU Execution Providers (QNN, OpenVINO, VitisAI, TensorRT RTX, MIGraphX, WebGPU), legacy DirectML status, and priority fallback |
| https://huggingface.co/docs/safetensors/index | Hugging Face | Safetensors Format Documentation (current) | 2026-12-21 | Safe zero-copy tensor serialization eliminating Python pickle deserialization RCE |
