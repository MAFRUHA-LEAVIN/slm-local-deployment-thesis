# Experimental environment

Ollama: NVIDIA L40S, image `ollama/ollama:latest`, version 0.30.7 at final verification, host port 39434 mapped to 11434. Seed 42, temperature 0, 512 output tokens, context 4096, keep_alive 0.

Mamba: PyTorch 2.5.1, CUDA 12.4, BF16, Transformers >=4.48,<5 (exact installed version unavailable), greedy decoding, seed 42, 512 output tokens, 4096 input tokens. Optimized Mamba fast path unavailable. Six separate processes on physical GPU 2.

Dream: PyTorch 2.5.1, CUDA 12.4, Transformers 4.46.2, BF16, native diffusion_generate, seed 42, 512 output tokens, 512 steps, temperature 0.1, top_p 0.95, entropy algorithm, alg_temp 0.0. Physical GPU 2.

The Mamba Dockerfile is assembled from recorded package settings; exact dependency lock and image digest are unavailable.
