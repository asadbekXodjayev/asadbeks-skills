# 10 — Hugging Face Ecosystem

Everything for working with the Hugging Face Hub: the CLI, datasets, Spaces, cloud GPU training/eval jobs, and paper publishing.

| Skill | Description |
|---|---|
| [`hf-cli`](hf-cli/SKILL.md) | The Hugging Face Hub CLI (`hf`) — auth, cache, Buckets, jobs, repos, discussions/PRs, browsing models/datasets/spaces/papers, collections, webhooks, Inference Endpoints. Replaces the deprecated `huggingface-cli`. |
| [`hugging-science`](hugging-science/SKILL.md) | Curated catalog of scientific datasets/models/blogs/Spaces for AI/ML work in biology, chemistry, physics, astronomy, climate, genomics, materials, medicine, and more. |
| [`huggingface-best`](huggingface-best/SKILL.md) | Finds the best/top/recommended model for a task and compares models by benchmark scores. |
| [`huggingface-community-evals`](huggingface-community-evals/SKILL.md) | Runs evaluations for Hub models using inspect-ai and lighteval on local hardware — backend selection across vLLM/Transformers/accelerate. |
| [`huggingface-datasets`](huggingface-datasets/SKILL.md) | Dataset Viewer API workflows — subset/split metadata, row pagination, text search, filters, parquet downloads, size/statistics. |
| [`huggingface-gradio`](huggingface-gradio/SKILL.md) | Build Gradio web UIs and demos in Python — components, event listeners, layouts, chatbots. |
| [`huggingface-llm-trainer`](huggingface-llm-trainer/SKILL.md) | Train/fine-tune language and vision models via TRL or Unsloth on Hugging Face Jobs — SFT/DPO/GRPO/reward modeling, GGUF conversion, cost estimation. |
| [`huggingface-local-models`](huggingface-local-models/SKILL.md) | Select and run local models with llama.cpp/GGUF on CPU, Mac Metal, CUDA, or ROCm — quant selection, OpenAI-compatible local serving. |
| [`huggingface-lora-space-builder`](huggingface-lora-space-builder/SKILL.md) | Build/publish a Gradio demo on Spaces for a user-provided LoRA (Qwen-Image, FLUX, SDXL, LTX-Video, Wan, etc.) — ZeroGPU by default, private Space. |
| [`huggingface-paper-publisher`](huggingface-paper-publisher/SKILL.md) | Publish/manage research papers on the Hub — paper pages, links to models/datasets, authorship claims, markdown articles. |
| [`huggingface-papers`](huggingface-papers/SKILL.md) | Look up and read HF paper pages / arXiv papers in markdown, with structured metadata (authors, linked models/datasets/spaces, GitHub repo). |
| [`huggingface-spaces`](huggingface-spaces/SKILL.md) | Build/deploy/maintain apps on Spaces — Gradio/Docker/Static SDKs, ZeroGPU + dedicated hardware, model loading, debugging, inference providers. |
| [`huggingface-tool-builder`](huggingface-tool-builder/SKILL.md) | Builds reusable scripts/tools that fetch, enrich, or process data via the Hugging Face API, especially for chained or repeated/automated tasks. |
| [`huggingface-trackio`](huggingface-trackio/SKILL.md) | Track/visualize ML training experiments with Trackio — real-time dashboards, webhook alerts, HF Space syncing. |
| [`huggingface-vision-trainer`](huggingface-vision-trainer/SKILL.md) | Train/fine-tune vision models (object detection, classification, SAM/SAM2 segmentation) on HF Jobs cloud GPUs — COCO prep, Albumentations, mAP/mAR eval. |
| [`huggingface-zerogpu`](huggingface-zerogpu/SKILL.md) | ZeroGPU-specific coding patterns — `@spaces.GPU`, process isolation, `gr.State` semantics, no `torch.compile` (use AoTI), CUDA wheel-only builds. |
