# 13 — ML Frameworks, Training & RL

General-purpose ML libraries, GPU-cloud platforms, and reinforcement-learning/simulation frameworks that sit outside the numbered research-pipeline taxonomy.

| Skill | Description |
|---|---|
| [`transformers`](transformers/SKILL.md) | Hugging Face Transformers — `AutoModel`, pipeline inference, text generation, `Trainer` fine-tuning across NLP/vision/audio/multimodal. |
| [`transformers-js`](transformers-js/SKILL.md) | Run state-of-the-art ML models directly in JS/TS — NLP, vision, audio, multimodal; browsers and Node/Bun/Deno via WebGPU/WASM. |
| [`pytorch-lightning`](pytorch-lightning/SKILL.md) | High-level PyTorch training framework — `Trainer`, automatic distributed training, callbacks, minimal boilerplate. |
| [`trl-training`](trl-training/SKILL.md) | Fine-tune LLMs with TRL — SFT, DPO, GRPO, KTO, RLOO, reward-model training via CLI. |
| [`train-sentence-transformers`](train-sentence-transformers/SKILL.md) | Train/fine-tune `SentenceTransformer` (bi-encoder), `CrossEncoder` (reranker), and `SparseEncoder` (SPLADE) models — loss selection, hard-negative mining, LoRA, Matryoshka, Hub publishing. |
| [`torch-geometric`](torch-geometric/SKILL.md) | PyTorch Geometric for GNNs — node/link/graph classification, GCN/GAT/GraphSAGE/GIN message passing, heterogeneous graphs, neighbor sampling. |
| [`optimize-for-gpu`](optimize-for-gpu/SKILL.md) | GPU-accelerate Python with CuPy, Numba CUDA, Warp, cuDF, cuML, cuGraph, and more — 10-1000× speedups for NumPy/pandas/scikit-learn/NetworkX/GeoPandas/Faiss workloads. |
| [`modal`](modal/SKILL.md) | Serverless cloud platform for on-demand Python/GPU — training, fine-tuning, inference, web endpoints, batch jobs, scaling to cloud containers. |
| [`stable-baselines3`](stable-baselines3/SKILL.md) | Production-ready RL algorithms (PPO, SAC, DQN, TD3, DDPG, A2C) with a scikit-learn-like API — standard experiments, Gymnasium environments. |
| [`pufferlib`](pufferlib/SKILL.md) | High-performance RL framework for speed/scale — vectorized environments, multi-agent systems, Atari/Procgen/NetHack integration, 2-10× speedups. |
| [`pymoo`](pymoo/SKILL.md) | Multi-objective optimization in Python. |
| [`simpy`](simpy/SKILL.md) | Process-based discrete-event simulation — manufacturing, service operations, network traffic, logistics, resource-contention systems. |
