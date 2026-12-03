# Objective metrics (SSIM, DINOv2, CLIP)

The paper reports three frame-similarity metrics next to the judge score S<sub>recon</sub> (main reconstruction table, appendix table and the objective-metrics figure). They are not part of S<sub>recon</sub>; they show that pixel and embedding similarity rank models roughly like the judges but compress them into a narrow band.

## Quick start

Put one rendered video per clip in a folder (`runs/my_model/<clip_id>.mp4`), then:

```bash
pip install -r eval/objective/requirements.txt
python eval/objective/objective_metrics.py --pred runs/my_model
```

The reference frames are downloaded from the [Hugging Face dataset](https://huggingface.co/datasets/marcuskwan/ReelCodeBench) on first use (about 0.8 GB). The script prints the SSIM, DINOv2 and CLIP scores and writes per-clip results to `results/my_model_objective.jsonl` (summary in `results/my_model_objective.summary.json`). A rerun skips clips already scored and retries the others.

Options: `--data` to use a local copy of the dataset, `--out` for another output file, `--clips` to score only a few clips, `--device` to pick a device. A GPU is recommended (fp16 on CUDA); ffmpeg is taken from `PATH` or from `imageio-ffmpeg`.

## What is computed

| | |
|---|---|
| Reference frames | the dataset frames `frames/<clip_id>/fXX_tYY.YY.jpg`: one frame every 0.5 s from t = 0 (2 fps), at most 120 per clip (longer clips get 120 frames evenly spread), long side 768 px, JPEG |
| Candidate frames | grabbed from the rendered video with ffmpeg at exactly the same timestamps (clamped to the last frame if the render is shorter), scaled to long side 768 px, JPEG quality 3 |
| Frames per clip | at most 16 pairs, evenly spaced over the reference frames, first frame included |
| SSIM | `skimage.metrics.structural_similarity` on grayscale frames resized to 256 × 256, `data_range=255`, default 7 × 7 uniform window |
| DINOv2 | cosine similarity of the CLS token of [`facebook/dinov2-base`](https://huggingface.co/facebook/dinov2-base) (default processor: resize 256, center crop 224) |
| CLIP | cosine similarity of the projected image embedding of [`openai/clip-vit-large-patch14`](https://huggingface.co/openai/clip-vit-large-patch14) (default processor: resize 224, center crop 224) |
| Per clip | mean of each metric over the frame pairs |
| Per model | mean over the 420 clips, × 100 |
