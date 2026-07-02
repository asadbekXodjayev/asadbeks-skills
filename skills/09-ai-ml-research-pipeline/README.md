# 09 — AI/ML Research Pipeline

A 23-part taxonomy (98 individual `SKILL.md` capability files) covering the entire ML research lifecycle end to end, from picking a model architecture through distributed training, safety, evaluation, serving, and publishing the resulting paper. Each numbered folder is a category containing several independent, focused skills — copy the specific sub-skill folder you need into `~/.claude/skills/`, or the whole numbered folder to get the category.

Plus [`0-autoresearch-skill`](0-autoresearch-skill/SKILL.md) — **Autoresearch**: orchestrates end-to-end autonomous AI research projects with a two-loop architecture (inner loop = rapid experiment iteration against a clear target; outer loop = synthesis, pattern-finding, research-direction steering). Routes to the domain skills below, supports continuous operation via `/loop`, and produces presentations/papers.

## 01 — Model Architecture
| Skill | Description |
|---|---|
| [`torchtitan`](01-model-architecture/torchtitan/SKILL.md) | PyTorch-native distributed LLM pretraining with 4D parallelism (FSDP2, TP, PP, CP) — Llama 3.1/DeepSeek V3/custom models from 8 to 512+ GPUs, Float8, `torch.compile`. |
| [`rwkv`](01-model-architecture/rwkv/SKILL.md) | RNN+Transformer hybrid with O(n) inference, linear time, infinite context, no KV cache — train parallel like GPT, infer sequential like an RNN. |
| [`mamba`](01-model-architecture/mamba/SKILL.md) | State-space model, O(n) vs Transformers' O(n²) — 5× faster inference, million-token sequences, no KV cache. |
| [`nanogpt`](01-model-architecture/nanogpt/SKILL.md) | Educational GPT implementation in ~300 lines (Karpathy) — reproduces GPT-2 124M on OpenWebText; clean, hackable. |
| [`litgpt`](01-model-architecture/litgpt/SKILL.md) | 20+ pretrained architectures (Llama, Gemma, Phi, Qwen, Mistral) via Lightning AI's LitGPT — single-file implementations, no abstraction layers. |

## 02 — Tokenization
| Skill | Description |
|---|---|
| [`sentencepiece`](02-tokenization/sentencepiece/SKILL.md) | Language-independent tokenizer over raw Unicode — BPE/Unigram, 50k sentences/sec, used by T5/ALBERT/XLNet/mBART. |
| [`huggingface-tokenizers`](02-tokenization/huggingface-tokenizers/SKILL.md) | Rust-based fast tokenizers (BPE/WordPiece/Unigram) — 1GB in <20s, custom vocab training, alignment tracking. |

## 03 — Fine-Tuning
| Skill | Description |
|---|---|
| [`unsloth`](03-fine-tuning/unsloth/SKILL.md) | 2-5× faster fine-tuning, 50-80% less memory, LoRA/QLoRA optimization. |
| [`peft`](03-fine-tuning/peft/SKILL.md) | Parameter-efficient fine-tuning (LoRA, QLoRA, 25+ methods) for 7B-70B models on limited GPU memory; HuggingFace's official library. |
| [`llama-factory`](03-fine-tuning/llama-factory/SKILL.md) | No-code WebUI fine-tuning, 100+ models, 2-8-bit QLoRA, multimodal support. |
| [`axolotl`](03-fine-tuning/axolotl/SKILL.md) | YAML-config fine-tuning, 100+ models, LoRA/QLoRA, DPO/KTO/ORPO/GRPO, multimodal. |

## 04 — Mechanistic Interpretability
| Skill | Description |
|---|---|
| [`transformer-lens`](04-mechanistic-interpretability/transformer-lens/SKILL.md) | Inspect/manipulate transformer internals via HookPoints and activation caching — reverse-engineer model algorithms, attention patterns, activation patching. |
| [`saelens`](04-mechanistic-interpretability/saelens/SKILL.md) | Train/analyze Sparse Autoencoders to decompose activations into interpretable features — superposition, monosemantic representations. |
| [`pyvene`](04-mechanistic-interpretability/pyvene/SKILL.md) | Causal interventions on PyTorch models via a declarative intervention framework — causal tracing, interchange intervention training. |
| [`nnsight`](04-mechanistic-interpretability/nnsight/SKILL.md) | Interpret/manipulate neural network internals with optional NDIF remote execution — run experiments on 70B+ models without local GPUs. |

## 05 — Data Processing
| Skill | Description |
|---|---|
| [`ray-data`](05-data-processing/ray-data/SKILL.md) | Scalable streaming data processing for ML workloads across CPU/GPU — Parquet/CSV/JSON/images, batch inference, distributed ETL. |
| [`nemo-curator`](05-data-processing/nemo-curator/SKILL.md) | GPU-accelerated data curation for LLM training — fuzzy/semantic dedup, 30+ quality-filter heuristics, PII redaction, NSFW detection. |

## 06 — Post-Training
| Skill | Description |
|---|---|
| [`verl`](06-post-training/verl/SKILL.md) | RLHF/GRPO/PPO LLM post-training at scale via Volcano Engine RL, flexible infra backends. |
| [`torchforge`](06-post-training/torchforge/SKILL.md) | PyTorch-native agentic RL (Meta) separating infra from algorithms — clean abstractions, Monarch + TorchTitan scaling. |
| [`trl-fine-tuning`](06-post-training/trl-fine-tuning/SKILL.md) | SFT, DPO, PPO/GRPO, reward-model training via HuggingFace TRL. |
| [`slime`](06-post-training/slime/SKILL.md) | LLM post-training RL via Megatron+SGLang — GLM models, custom data-generation workflows. |
| [`miles`](06-post-training/miles/SKILL.md) | Enterprise-grade RL training (production fork of `slime`) — large MoE models with FP8/INT4, train-inference alignment, speculative RL. |
| [`openrlhf`](06-post-training/openrlhf/SKILL.md) | High-performance RLHF with Ray+vLLM — PPO/GRPO/RLOO/DPO for 7B-70B+ models, 2× faster than DeepSpeedChat. |
| [`simpo`](06-post-training/simpo/SKILL.md) | Simple Preference Optimization — reference-free DPO alternative, better AlpacaEval scores, no reference model needed. |
| [`grpo-rl-training`](06-post-training/grpo-rl-training/SKILL.md) | GRPO/RL fine-tuning with TRL for reasoning and task-specific training. |

## 07 — Safety & Alignment
| Skill | Description |
|---|---|
| [`constitutional-ai`](07-safety-alignment/constitutional-ai/SKILL.md) | Anthropic's method for training harmless AI — supervised self-critique/revision, then RLAIF. Powers Claude's safety system. |
| [`prompt-guard`](07-safety-alignment/prompt-guard/SKILL.md) | Meta's 86M prompt-injection/jailbreak detector — 99%+ TPR, <1% FPR, <2ms GPU, 8 languages. |
| [`nemo-guardrails`](07-safety-alignment/nemo-guardrails/SKILL.md) | NVIDIA's runtime safety framework — jailbreak detection, I/O validation, fact-checking, hallucination/PII/toxicity detection, Colang 2.0 DSL. |
| [`llamaguard`](07-safety-alignment/llamaguard/SKILL.md) | Meta's 7-8B moderation model for LLM I/O filtering across 6 safety categories, 94-95% accuracy. |

## 08 — Distributed Training
| Skill | Description |
|---|---|
| [`ray-train`](08-distributed-training/ray-train/SKILL.md) | Distributed training orchestration from laptop to 1000s of nodes — Ray Tune HPO, fault tolerance, elastic scaling. |
| [`pytorch-lightning`](08-distributed-training/pytorch-lightning/SKILL.md) | High-level PyTorch `Trainer` — automatic DDP/FSDP/DeepSpeed, callbacks, minimal boilerplate. |
| [`megatron-core`](08-distributed-training/megatron-core/SKILL.md) | NVIDIA Megatron-Core for 2B-462B parameter models — tensor/pipeline/sequence/context/expert parallelism, 47% MFU on H100. |
| [`accelerate`](08-distributed-training/accelerate/SKILL.md) | Simplest distributed-training API — 4 lines to add DeepSpeed/FSDP/Megatron/DDP support to any PyTorch script. |
| [`pytorch-fsdp2`](08-distributed-training/pytorch-fsdp2/SKILL.md) | PyTorch FSDP2 (`fully_shard`) setup — sharding, mixed precision/offload, DTensor-based distributed checkpointing. |
| [`deepspeed`](08-distributed-training/deepspeed/SKILL.md) | ZeRO optimization stages, pipeline parallelism, FP16/BF16/FP8, 1-bit Adam, sparse attention. |

## 09 — Infrastructure
| Skill | Description |
|---|---|
| [`lambda-labs`](09-infrastructure/lambda-labs/SKILL.md) | Reserved/on-demand GPU cloud instances — SSH access, persistent filesystems, multi-node clusters. |
| [`modal`](09-infrastructure/modal/SKILL.md) | Serverless GPU cloud — on-demand GPU access, deploy ML models as APIs, batch jobs with auto-scaling. |
| [`skypilot`](09-infrastructure/skypilot/SKILL.md) | Multi-cloud ML orchestration with automatic cost optimization — spot instances with auto-recovery, cross-provider GPU cost optimization. |

## 10 — Optimization
| Skill | Description |
|---|---|
| [`ml-training-recipes`](10-optimization/ml-training-recipes/SKILL.md) | Battle-tested PyTorch training recipes across domains (LLM/vision/diffusion/medical/protein/genomics) — optimizer selection, LR scheduling, mixed precision, debugging loss spikes/OOM. |
| [`flash-attention`](10-optimization/flash-attention/SKILL.md) | 2-4× attention speedup, 10-20× memory reduction — PyTorch SDPA, flash-attn library, H100 FP8, sliding-window attention. |
| [`gptq`](10-optimization/gptq/SKILL.md) | Post-training 4-bit quantization — 70B/405B models on consumer GPUs, <2% perplexity loss, 3-4× inference speedup. |
| [`hqq`](10-optimization/hqq/SKILL.md) | Half-Quadratic Quantization without calibration data — 4/3/2-bit precision, fast workflows, vLLM/HF Transformers compatible. |
| [`gguf`](10-optimization/gguf/SKILL.md) | GGUF format + llama.cpp quantization for CPU/GPU inference on consumer hardware and Apple Silicon, 2-8 bit, no GPU required. |
| [`awq`](10-optimization/awq/SKILL.md) | Activation-aware weight quantization, 4-bit, 3× speedup, better accuracy retention than GPTQ — MLSys 2024 Best Paper. |
| [`bitsandbytes`](10-optimization/bitsandbytes/SKILL.md) | 8-bit/4-bit LLM quantization — 50-75% memory reduction, INT8/NF4/FP4, QLoRA training, 8-bit optimizers. |

## 11 — Evaluation
| Skill | Description |
|---|---|
| [`nemo-evaluator`](11-evaluation/nemo-evaluator/SKILL.md) | 100+ benchmarks across 18+ harnesses (MMLU, HumanEval, GSM8K, safety, VLM) — local Docker, Slurm HPC, or cloud. |
| [`lm-evaluation-harness`](11-evaluation/lm-evaluation-harness/SKILL.md) | 60+ academic benchmarks (MMLU, HumanEval, GSM8K, TruthfulQA, HellaSwag) — the EleutherAI/HuggingFace industry standard. |
| [`bigcode-evaluation-harness`](11-evaluation/bigcode-evaluation-harness/SKILL.md) | Code-generation evaluation — HumanEval, MBPP, MultiPL-E, 15+ benchmarks, pass@k metrics. |

## 12 — Inference Serving
| Skill | Description |
|---|---|
| [`vllm`](12-inference-serving/vllm/SKILL.md) | High-throughput LLM serving via PagedAttention + continuous batching — OpenAI-compatible endpoints, GPTQ/AWQ/FP8 quantization, tensor parallelism. |
| [`tensorrt-llm`](12-inference-serving/tensorrt-llm/SKILL.md) | NVIDIA TensorRT inference optimization for A100/H100 — 10-100× faster than PyTorch, FP8/INT4, in-flight batching. |
| [`sglang`](12-inference-serving/sglang/SKILL.md) | Fast structured generation with RadixAttention prefix caching — JSON/regex output, constrained decoding, 5× faster than vLLM with prefix sharing. |
| [`llama-cpp`](12-inference-serving/llama-cpp/SKILL.md) | CPU/Apple Silicon/consumer-GPU inference without NVIDIA hardware — GGUF quantization, 4-10× CPU speedup vs PyTorch. |

## 13 — MLOps
| Skill | Description |
|---|---|
| [`weights-and-biases`](13-mlops/weights-and-biases/SKILL.md) | Experiment tracking, real-time training visualization, hyperparameter sweeps, model registry — collaborative MLOps. |
| [`tensorboard`](13-mlops/tensorboard/SKILL.md) | Training-metric visualization, histograms, experiment comparison, model graphs, profiling. |
| [`swanlab`](13-mlops/swanlab/SKILL.md) | Open-source experiment tracking — local/self-hosted dashboards, lightweight media logging. |
| [`mlflow`](13-mlops/mlflow/SKILL.md) | Framework-agnostic ML lifecycle — experiment tracking, versioned model registry, deployment, reproducibility. |

## 14 — Agents
| Skill | Description |
|---|---|
| [`llamaindex`](14-agents/llamaindex/SKILL.md) | Data framework for RAG apps — 300+ document connectors, indexing, query engines, agents, multi-modal support. |
| [`langchain`](14-agents/langchain/SKILL.md) | LLM-app framework — agents, chains, RAG, 500+ integrations, ReAct agents, tool calling, memory. |
| [`crewai`](14-agents/crewai/SKILL.md) | Multi-agent orchestration for autonomous AI collaboration — role-based teams with memory, sequential/hierarchical execution, no LangChain dependency. |
| [`autogpt`](14-agents/autogpt/SKILL.md) | Autonomous agent platform — visual workflow agents, persistent deployment, multi-step automation. |
| [`a-evolve`](14-agents/a-evolve/SKILL.md) | Automatically evolves/optimizes AI agents via LLM-driven evolution algorithms — self-improving agents, prompt/skill optimization against benchmarks. |

## 15 — RAG
| Skill | Description |
|---|---|
| [`sentence-transformers`](15-rag/sentence-transformers/SKILL.md) | 5000+ pretrained models for sentence/text/image embeddings — semantic similarity, clustering, retrieval, multilingual/multimodal. |
| [`qdrant`](15-rag/qdrant/SKILL.md) | High-performance vector similarity search — hybrid search with filtering, Rust-powered scalable storage. |
| [`pinecone`](15-rag/pinecone/SKILL.md) | Managed vector DB for production AI — auto-scaling, hybrid dense+sparse search, <100ms p95 latency, serverless. |
| [`faiss`](15-rag/faiss/SKILL.md) | Meta's library for billions-scale similarity search and clustering — GPU acceleration, Flat/IVF/HNSW indexes. |
| [`chroma`](15-rag/chroma/SKILL.md) | Open-source embedding database — vector + full-text search, metadata filtering, notebook-to-production scaling. |

## 16 — Prompt Engineering
| Skill | Description |
|---|---|
| [`outlines`](16-prompt-engineering/outlines/SKILL.md) | Guaranteed valid JSON/XML/code structure during generation — Pydantic type-safe outputs, local model support (Transformers/vLLM). |
| [`guidance`](16-prompt-engineering/guidance/SKILL.md) | Constrain LLM output with regex/grammars — Microsoft Research's structured generation framework. |
| [`instructor`](16-prompt-engineering/instructor/SKILL.md) | Extract structured data from LLM responses with Pydantic validation — auto-retry, streaming partial results. |
| [`dspy`](16-prompt-engineering/dspy/SKILL.md) | Declarative LM programming — automatic prompt optimization, modular RAG systems and agents (Stanford NLP). |

## 17 — Observability
| Skill | Description |
|---|---|
| [`phoenix`](17-observability/phoenix/SKILL.md) | Open-source AI observability — LLM tracing, dataset evaluation, real-time production monitoring. |
| [`langsmith`](17-observability/langsmith/SKILL.md) | LLM observability platform — tracing, output evaluation against datasets, systematic testing pipelines. |

## 18 — Multimodal
| Skill | Description |
|---|---|
| [`whisper`](18-multimodal/whisper/SKILL.md) | OpenAI's speech recognition — 99 languages, transcription, translation, 6 model sizes (39M-1550M params). |
| [`stable-diffusion`](18-multimodal/stable-diffusion/SKILL.md) | Text-to-image generation via HuggingFace Diffusers — image-to-image, inpainting, custom pipelines. |
| [`segment-anything`](18-multimodal/segment-anything/SKILL.md) | Zero-shot image segmentation — segment via points/boxes/masks, or auto-generate all object masks. |
| [`clip`](18-multimodal/clip/SKILL.md) | OpenAI's vision-language model — zero-shot classification, image-text matching, cross-modal retrieval. |
| [`llava`](18-multimodal/llava/SKILL.md) | Large Language and Vision Assistant — visual instruction tuning, multi-turn image chat, VQA. |
| [`openvla-oft`](18-multimodal/openvla-oft/SKILL.md) | Fine-tune/evaluate OpenVLA-OFT robot-action-generation policies — LoRA, FiLM conditioning, LIBERO/ALOHA setups. |
| [`cosmos-policy`](18-multimodal/cosmos-policy/SKILL.md) | Evaluate NVIDIA Cosmos Policy on LIBERO/RoboCasa — headless GPU eval, inference-latency profiling. |
| [`openpi`](18-multimodal/openpi/SKILL.md) | Fine-tune/serve Physical Intelligence OpenPI robot-policy models (pi0/pi0-fast/pi0.5) via JAX or PyTorch. |
| [`blip-2`](18-multimodal/blip-2/SKILL.md) | Vision-language pretraining bridging frozen image encoders and LLMs — captioning, VQA, retrieval, multimodal chat. |
| [`audiocraft`](18-multimodal/audiocraft/SKILL.md) | Audio generation — text-to-music (MusicGen), text-to-sound (AudioGen), melody-conditioned generation. |

## 19 — Emerging Techniques
| Skill | Description |
|---|---|
| [`speculative-decoding`](19-emerging-techniques/speculative-decoding/SKILL.md) | 1.5-3.6× LLM inference speedup — draft models, Medusa heads, lookahead/Jacobi decoding, tree-based attention. |
| [`moe-training`](19-emerging-techniques/moe-training/SKILL.md) | Mixture-of-Experts training (DeepSpeed/HuggingFace) — Mixtral/DeepSeek-V3-style sparse architectures, routing, load balancing. |
| [`model-pruning`](19-emerging-techniques/model-pruning/SKILL.md) | Wanda/SparseGPT pruning — 50% sparsity with minimal accuracy loss, structured/unstructured/N:M sparsity. |
| [`long-context`](19-emerging-techniques/long-context/SKILL.md) | RoPE/YaRN/ALiBi/position interpolation to extend context windows to 32k-128k+ tokens. |
| [`knowledge-distillation`](19-emerging-techniques/knowledge-distillation/SKILL.md) | Compress models via teacher→student distillation — temperature scaling, soft targets, reverse KLD. |
| [`model-merging`](19-emerging-techniques/model-merging/SKILL.md) | Merge fine-tuned models without retraining (mergekit) — SLERP, TIES-Merging, DARE, task arithmetic. |

## 20 — ML Paper Writing
| Skill | Description |
|---|---|
| [`ml-paper-writing`](20-ml-paper-writing/ml-paper-writing/SKILL.md) | Publication-ready ML/AI papers for NeurIPS/ICML/ICLR/ACL/AAAI/COLM — drafting, argument structuring, citation verification. |
| [`systems-paper-writing`](20-ml-paper-writing/systems-paper-writing/SKILL.md) | Systems-paper writing for OSDI/SOSP/ASPLOS/NSDI/EuroSys — structural blueprints, venue checklists, LaTeX templates. |
| [`presenting-conference-talks`](20-ml-paper-writing/presenting-conference-talks/SKILL.md) | Generates conference talk decks (Beamer LaTeX PDF + editable PPTX) with speaker notes from a compiled paper. |
| [`academic-plotting`](20-ml-paper-writing/academic-plotting/SKILL.md) | Publication-quality figures from paper context — architecture diagrams via Gemini, data-driven charts via matplotlib/seaborn. |

## 21 — Research Ideation
| Skill | Description |
|---|---|
| [`creative-thinking-for-research`](21-research-ideation/creative-thinking-for-research/SKILL.md) | Cognitive-science creative-thinking frameworks for CS/AI research ideation — combinatorial creativity, analogical reasoning. |
| [`brainstorming-research-ideas`](21-research-ideation/brainstorming-research-ideas/SKILL.md) | Structured ideation frameworks for discovering high-impact research directions and pivots. |

## 22 — Agent-Native Research Artifact (ARA)
| Skill | Description |
|---|---|
| [`compiler`](22-agent-native-research-artifact/compiler/SKILL.md) | Compiles papers/repos/logs/notes into a complete Agent-Native Research Artifact — cognitive layer (claims/concepts/heuristics), physical layer (configs/code), exploration graph, grounded evidence. |
| [`rigor-reviewer`](22-agent-native-research-artifact/rigor-reviewer/SKILL.md) | ARA Seal Level-2 semantic epistemic review — scores 6 dimensions (evidence relevance, falsifiability, scope, coherence, exploration integrity, rigor), Strong-Accept-to-Reject recommendation. |
| [`research-manager`](22-agent-native-research-artifact/research-manager/SKILL.md) | Session-epilogue provenance recorder — scans conversation history to extract decisions/experiments/dead-ends/pivots into the `ara/` directory with provenance tags. |
