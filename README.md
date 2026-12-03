<h1 align="center">ReelCodeBench</h1>

<p align="center"><b>ReelCodeBench: Can Frontier LLMs Edit What They Rebuild?</b></p>

<p align="center">
  <a href="https://mrakas.github.io/reelcode">🍎 Project Page</a> ·
  <a href="https://arxiv.org/abs/2611.36565">📖 Paper</a> ·
  <a href="https://huggingface.co/papers/2611.36565">🤗 HF Paper</a> ·
  <a href="https://huggingface.co/datasets/marcuskwan/ReelCodeBench">📊 Dataset</a> ·
  <a href="#-leaderboard">🏆 Leaderboard</a>
</p>

<p align="center">
  <a href="https://arxiv.org/abs/2611.36565"><img src="https://img.shields.io/badge/arXiv-2611.36565-b31b1b.svg" alt="arXiv"></a>
  <a href="https://huggingface.co/datasets/marcuskwan/ReelCodeBench"><img src="https://img.shields.io/badge/🤗%20Dataset-ReelCodeBench-ffcc4d.svg" alt="Dataset"></a>
  <a href="https://mrakas.github.io/reelcode"><img src="https://img.shields.io/badge/Project-Page-4b7bec.svg" alt="Project Page"></a>
</p>

This is the official repository for ReelCodeBench, with the project page, evaluation code, and dataset links. ReelCodeBench tests whether a model can rebuild a motion-graphics video as code from pixels alone, and then edit its own program on request.

https://github.com/user-attachments/assets/b5083696-615d-4cd9-bbf7-1643d81ea2f6

<p align="center">
  <img src="docs/static/images/teaser.webp" alt="ReelCodeBench overview: reconstruct a video as a program, edit the program, and score both with checklist judges" width="100%">
</p>

## 📊 Leaderboard at a Glance

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/figures/leaderboard-dark.svg">
    <img src="docs/figures/leaderboard-light.svg" alt="ReelCodeBench leaderboard: reconstruction and editing scores of all evaluated models" width="100%">
  </picture>
</p>

Scores follow the paper protocol: two judges (Sol 6.1 and Sonnet 5.5) averaged over 420 clips and 420 edit tasks. See the [full leaderboard](#-leaderboard) for sub-scores, and the [project page](https://mrakas.github.io/reelcode/#leaderboard) for the interactive version.

## 🌟 News

- **[2026-12]** A [one-minute video](https://mrakas.github.io/reelcode/#video) introduces the benchmark.
- **[2026-11]** The paper is on [arXiv](https://arxiv.org/abs/2611.36565) and [Hugging Face Papers](https://huggingface.co/papers/2611.36565).
- **[2026-11]** The [dataset](https://huggingface.co/datasets/marcuskwan/ReelCodeBench) is public on Hugging Face.
- **[2026-11]** Leaderboard updated with GPT-6.2 Sol, Qwen4 Max, HY4, MiMo-V2.6-Pro, GLM 5.4 and HY4 Flash.
- **[2026-11]** [Project page](https://mrakas.github.io/reelcode) released.

## 🎬 Overview

- **Reconstruction.** The model sees only a reference video and writes a program (HTML, SVG, Canvas or Three.js) that renders the same video.
- **Editing.** The model receives a natural-language instruction and edits its own program. Each instruction holds one to three changes, labelled *Where* (spatial), *When* (temporal) or *How* (appearance).
- **Judging.** Vision-language judges score rendered frames against fixed checklists. Reconstruction uses rubric items plus holistic ratings: S<sub>recon</sub> = 50·R + 50·H. Editing uses completion, keep rate and quality: S<sub>edit</sub> = 100·√(C·(0.5K + 0.5Q)).

<p align="center">
  <img src="docs/static/images/pipeline.webp" alt="Benchmark construction and evaluation protocol" width="100%">
</p>

### Benchmark at a glance

| | |
|---|---|
| Clips | **420** motion-graphics videos, from few-second clips to three-minute explainers |
| Sources | LottieFiles 162 · YouTube and other video sites 87 · LemoLab 74 · web code / GitHub 60 · X 37 |
| Edit tasks | **420** (one per clip), with 123 / 170 / 127 tasks holding 1 / 2 / 3 changes |
| Edit requirements | **844**: Where 301 · When 311 · How 232 |
| Output formats | HTML, SVG, Canvas, Three.js |

## 🏆 Leaderboard

Scores are 0–100, averaged over the two judges. Best value in each column is in bold. Diffusion video models edit pixels directly, so they appear only under Editing and are not ranked.

### Reconstruction

| Model | S<sub>recon</sub> | Rubric R | Holistic H |
|---|---:|---:|---:|
| **Closed-source Models (API)** | | | |
| GPT-6 Astra | **70.7** | **72.2** | **69.2** |
| GPT-6.1 Sol | 69.7 | 71.2 | 68.2 |
| GPT-6.2 Sol | 66.4 | 67.3 | 65.5 |
| Claude Opus 5.5 | 63.0 | 61.5 | 64.5 |
| GPT-6.1 Terra | 59.7 | 57.4 | 61.9 |
| Gemini 4 Argon | 52.3 | 49.2 | 55.5 |
| Qwen4 Max | 47.7 | 42.7 | 52.8 |
| GPT-5.6 Sol | 45.5 | 39.3 | 51.7 |
| HY4 | 43.5 | 39.1 | 47.9 |
| GLM 5.4 | 43.3 | 34.5 | 52.1 |
| Claude Haiku 5.5 | 42.2 | 34.2 | 50.2 |
| Gemini 3.8 Flash | 40.1 | 32.3 | 47.9 |
| GPT-6 Luna | 39.8 | 33.8 | 45.8 |
| MiMo-V2.6-Pro | 38.0 | 29.5 | 46.6 |
| HY4 Flash | 33.5 | 24.2 | 42.7 |
| Claude Sonnet 5.5 | 32.7 | 23.9 | 41.5 |
| **Open-weight Models** | | | |
| Kimi-K3.1-Pro | 47.1 | 42.4 | 51.7 |
| DeepSeek-V4.1-Flash (1017) | 36.0 | 26.8 | 45.2 |
| MiMo-V2.6-Flash | 35.3 | 28.2 | 42.5 |
| HY4-preview | 32.7 | 29.1 | 36.3 |
| Qwen3.8-27B | 25.9 | 16.9 | 35.0 |
| GLM-5.3-Flash | 24.4 | 15.5 | 33.2 |

### Editing

| Model | S<sub>edit</sub> | Completion C | Keep K | Quality Q |
|---|---:|---:|---:|---:|
| **Closed-source Models (API)** | | | | |
| GPT-6.2 Sol | **63.4** | 71.8 | 65.8 | **56.4** |
| GPT-6 Astra | 61.2 | **72.1** | 60.8 | 52.8 |
| GPT-6.1 Terra | 59.9 | 70.6 | 59.6 | 53.7 |
| Claude Opus 5.5 | 59.5 | 70.5 | 58.1 | 54.0 |
| GPT-6.1 Sol | 58.6 | 68.2 | 60.1 | 51.2 |
| Gemini 4 Argon | 54.2 | 62.5 | 59.6 | 52.9 |
| Claude Haiku 5.5 | 52.2 | 63.7 | 52.8 | 49.8 |
| Qwen4 Max | 52.2 | 64.8 | 48.4 | 46.6 |
| GLM 5.4 | 49.4 | 62.1 | 45.3 | 46.8 |
| GPT-5.6 Sol | 48.7 | 57.9 | 53.9 | 47.3 |
| HY4 | 48.6 | 60.4 | 45.0 | 44.6 |
| MiMo-V2.6-Pro | 48.3 | 62.8 | 42.1 | 44.6 |
| Claude Sonnet 5.5 | 46.7 | 57.7 | 52.8 | 46.2 |
| Gemini 3.8 Flash | 44.5 | 52.4 | 50.5 | 47.2 |
| HY4 Flash | 43.7 | 56.9 | 38.8 | 41.9 |
| GPT-6 Luna | 43.5 | 52.1 | 52.9 | 46.1 |
| **Open-weight Models** | | | | |
| DeepSeek-V4.1-Flash (1017) | 45.2 | 54.5 | 47.6 | 47.6 |
| Kimi-K3.1-Pro | 44.6 | 51.6 | 53.0 | 46.4 |
| MiMo-V2.6-Flash | 39.2 | 48.0 | 44.2 | 42.5 |
| Qwen3.8-27B | 36.9 | 45.3 | 43.1 | 39.6 |
| HY4-preview | 36.2 | 46.1 | 31.8 | 32.0 |
| GLM-5.3-Flash | 33.7 | 42.1 | 43.5 | 36.9 |
| **Diffusion Video Generation Models** | | | | |
| MiniMax-H3 | 39.5 | 38.5 | **69.7** | 54.2 |
| Wan2.1-VACE-1.3B | 15.6 | 17.2 | 48.0 | 27.1 |

The chart and these tables are generated from the homepage data with `python leaderboard/make_chart.py`.

## ✅ Release TODO

- ✅ [arXiv paper released](https://arxiv.org/abs/2611.36565)
- ✅ [ReelCodeBench dataset released](https://huggingface.co/datasets/marcuskwan/ReelCodeBench)
- ✅ [Project page and leaderboard](https://mrakas.github.io/reelcode)
- ✅ Objective metrics (SSIM, DINOv2, CLIP)
- ☐ Evaluation code: renderer, solvers, judges and scoring

## 🚀 Quick Start

```bash
# Get the data
huggingface-cli download marcuskwan/ReelCodeBench --repo-type dataset --local-dir data/
```

The renderer, solver and judge scripts will be added here. The reconstruction, editing and judge prompts are listed in the paper appendix.

### Objective metrics (SSIM, DINOv2, CLIP)

Score your own reconstructions in two lines. Put one rendered video per clip in `runs/my_model/<clip_id>.mp4`, then:

```bash
pip install -r eval/objective/requirements.txt
python eval/objective/objective_metrics.py --pred runs/my_model
```

The reference frames download automatically from Hugging Face. Each clip is compared on up to 16 frame pairs taken at the same timestamps in the reference and the render: SSIM on 256 × 256 grayscale frames, and cosine similarity of `facebook/dinov2-base` CLS and `openai/clip-vit-large-patch14` image embeddings, averaged over the 420 clips (× 100). Details in [eval/objective/README.md](eval/objective/README.md).

## 📁 Repository Layout

```
docs/          project page (GitHub Pages: mrakas.github.io/reelcode)
eval/objective/ SSIM, DINOv2 and CLIP reconstruction metrics
docs/figures/  README leaderboard chart
leaderboard/   chart and table generator
```

## 📝 Citation

If you find this project useful, please cite:

```bibtex
@article{kwan2026reelcodebench,
  title   = {ReelCodeBench: Can Frontier LLMs Edit What They Rebuild?},
  author  = {Kwan, Hohin and Li, Hongyu and Yu, Hao and Tsai, Chi Hsu and
             Yang, Pei and Chen, Houyuan and Liu, Si and Rao, Anyi},
  journal = {arXiv preprint arXiv:2611.36565},
  eprint  = {2611.36565},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CV},
  year    = {2026},
  url     = {https://arxiv.org/abs/2611.36565}
}
```

## 📮 Submit Your Model

To add a model to the ReelCodeBench Leaderboard, email [marcuskwan2000@gmail.com](mailto:marcuskwan2000@gmail.com) with the model name, organization and a link (paper, model card or API docs), plus one of:

- **Model access:** an API endpoint or open weights, and we run the benchmark.
- **Your outputs:** the generated code for all 420 reconstruction and 420 editing tasks, which we render and score with the same pipeline as the leaderboard.

## 📬 Contact

For questions about ReelCodeBench, please email [marcuskwan2000@gmail.com](mailto:marcuskwan2000@gmail.com).
