<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=500&size=21&duration=2600&pause=1400&color=58A6FF&center=true&vCenter=true&width=620&height=44&lines=AI+Infra+%C2%B7+CUDA+Kernel+Optimization;Open+Source+%C2%B7+NVIDIA%2Fcccl+%2F+SGLang+%2F+JAX+%2F+DeepSpeed;RoboMaster+3SE+%C2%B7+Embedded+Control;Gated+Plasticity+%C2%B7+Research+in+Progress" alt="AI Infra · CUDA Kernel Optimization / Open Source · NVIDIA/cccl / SGLang / JAX / DeepSpeed / RoboMaster 3SE · Embedded Control / Gated Plasticity · Research in Progress" />
</p>

### Open Source (as of 2026-12-22)

**Merged upstream PRs**

- [NVIDIA/cccl #13180](https://github.com/NVIDIA/cccl/pull/13180): preserve cv-qualifiers across host `std::pointer_traits` specializations in Thrust and libcudacxx
- [jax-ml/jax #43471](https://github.com/jax-ml/jax/pull/43471): replace `float32` histogram with `jnp.bincount` in Megablox grouped matmul tile scheduling
- [deepspeedai/DeepSpeed #9303](https://github.com/deepspeedai/DeepSpeed/pull/9303): widen Triton `layer_norm` row offsets to `int64` to prevent `int32` pointer overflow
- [sgl-project/sglang #57264](https://github.com/sgl-project/sglang/pull/57264): validate packaged file completeness before symlinking the shared FlashInfer JIT source cache
- [deepspeedai/DeepSpeed #9312](https://github.com/deepspeedai/DeepSpeed/pull/9312): fix AutoTP fake output strides for non-contiguous inputs
- [openxla/xla #55641](https://github.com/openxla/xla/pull/55641): return nullopt for non-byte-aligned sub-byte dynamic slices in XLA:GPU
- [flashinfer-ai/flashinfer #10790](https://github.com/flashinfer-ai/flashinfer/pull/10790): fingerprint `quantization_cute_dsl_utils` in SM107 `mm_mxfp8` cache key
- [ggml-org/llama.cpp #34276](https://github.com/ggml-org/llama.cpp/pull/34276): report allocated `n_ctx` as `context_length` in router `/v1/models`
- [flashinfer-ai/flashinfer #10818](https://github.com/flashinfer-ai/flashinfer/pull/10818): promote large offsets to `int64` in cascade merge and persistent GEMM Triton kernels

**Open upstream PRs (38 under review)**

vLLM ×5 · FlagGems ×4 · FlashInfer ×3 · Apache TVM ×3 · NVIDIA/cccl ×2 · llama.cpp ×2 · PyTorch ×2 · PyTorch AO ×2 · Triton ×2 · Liger-Kernel ×1 · LMDeploy ×1 · MLCommons Inference ×1 · NVIDIA/Megatron-LM ×1 · NVIDIA/TensorRT-LLM ×1 · ONNX Runtime ×1 · OpenVINO ×1 · Apache TVM-TIRx ×1 · TileLang ×1 · ExecuTorch ×1 · CuPy ×1 · gRPC ×1 · Mooncake ×1


**Peer review**

Reviewed 50 upstream PRs across vLLM, SGLang, PyTorch, llama.cpp, CUTLASS, FlashAttention, NVIDIA/cccl, DeepSpeed, and more, focusing on correctness, kernel safety, and benchmark validity.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/lingquan11/lingquan11/output/github-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/lingquan11/lingquan11/output/github-snake.svg" />
  <img src="https://raw.githubusercontent.com/lingquan11/lingquan11/output/github-snake.svg" alt="GitHub contribution snake animation" />
</picture>
