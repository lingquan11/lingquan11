# Hi, I'm Justin 👋

I'm a first-year Electronic Information student at Southeast University in Nanjing, China. I'm learning CUDA and LLM inference by reading code, running small experiments, and contributing to the projects I use.

I also work on embedded control with RoboMaster 3SE. Someday I'd love to help design the chips that run these models.

## Open source

One question I like asking when I read a patch is *what's the smallest example that would break this?*

In a [vLLM review](https://github.com/vllm-project/vllm/pull/73353#pullrequestreview-6282952328), it was an image just one pixel wide. In [SGLang](https://github.com/sgl-project/sglang/pull/57002#pullrequestreview-6283025561), I asked what should happen if a model left out the expert count in two places. The code silently picked eight. I [came back after the next revision](https://github.com/sgl-project/sglang/pull/57002#issuecomment-7643648428) to see how the author handled it.

A few patches I've worked on:

- [DeepSpeed](https://github.com/deepspeedai/DeepSpeed/pull/9303) — Fixed an integer overflow when Triton layer normalization kernels calculate row offsets for large tensors.
- [NVIDIA CCCL](https://github.com/NVIDIA/cccl/pull/13180) — Helped preserve `const` and `volatile` qualifiers in Thrust pointer traits.
- [FlashInfer](https://github.com/flashinfer-ai/flashinfer/pull/10926) — Fixed a case where the autotuner searched only a subset of candidates even when full search was requested.
- [SGLang](https://github.com/sgl-project/sglang/pull/57264) — Added a check for missing files before reusing the shared FlashInfer source cache.

<details>
<summary>More patches</summary>

- [jax-ml/jax #43471](https://github.com/jax-ml/jax/pull/43471): replace `float32` histogram with `jnp.bincount` in Megablox grouped matmul tile scheduling
- [deepspeedai/DeepSpeed #9312](https://github.com/deepspeedai/DeepSpeed/pull/9312): fix AutoTP fake output strides for non-contiguous inputs
- [openxla/xla #55641](https://github.com/openxla/xla/pull/55641): return nullopt for non-byte-aligned sub-byte dynamic slices in XLA:GPU
- [flashinfer-ai/flashinfer #10790](https://github.com/flashinfer-ai/flashinfer/pull/10790): fingerprint `quantization_cute_dsl_utils` in SM107 `mm_mxfp8` cache key
- [ggml-org/llama.cpp #34276](https://github.com/ggml-org/llama.cpp/pull/34276): report allocated `n_ctx` as `context_length` in router `/v1/models`
- [flashinfer-ai/flashinfer #10818](https://github.com/flashinfer-ai/flashinfer/pull/10818): promote large offsets to `int64` in cascade merge and persistent GEMM Triton kernels

</details>

## A small thank you

At the end of 2026, I saved screenshots of some of the kind things people wrote on GitHub. A few were as short as *LGTM*.

To everyone who took the time to review my code, explain a design decision, or point out something I missed, thank you. I hope I can make someone else's first contributions feel as welcome as mine did.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/lingquan11/lingquan11/output/github-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/lingquan11/lingquan11/output/github-snake.svg" />
  <img src="https://raw.githubusercontent.com/lingquan11/lingquan11/output/github-snake.svg" alt="GitHub contribution snake animation" />
</picture>
