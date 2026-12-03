#!/usr/bin/env python
"""ReelCodeBench objective reconstruction metrics: SSIM, DINOv2 and CLIP.

For every clip, frames of the candidate (reconstructed) video are taken at the
same timestamps as the reference frames shipped with the dataset, and three
similarities are averaged over the frame pairs:

  SSIM    grayscale, both frames resized to 256x256, skimage defaults
          (7x7 uniform window, K1=0.01, K2=0.03, data_range=255)
  DINOv2  cosine of the CLS token of facebook/dinov2-base
  CLIP    cosine of the projected image embedding of openai/clip-vit-large-patch14

Model scores are means over the clips listed in data/reconstruction.jsonl
(420), times 100.

Frame selection: up to 16 frames evenly spaced over the reference grid
(2 fps, at most 120 frames per clip).

Usage:
  python eval/objective/objective_metrics.py --pred runs/my_model

--pred holds one rendered video per clip, as <clip_id>.mp4 or <clip_id>/out.mp4.
The reference frames are downloaded from Hugging Face on first use (about
0.8 GB); pass --data to use a local copy of the dataset instead. Results go to
results/<pred folder name>_objective.jsonl unless --out is given.
"""
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

import numpy as np
from PIL import Image

DATASET = "marcuskwan/ReelCodeBench"
MAX_FRAMES = 16          # frame pairs per clip
LONG_SIDE = 768          # frames are stored with this long side, like the dataset frames


# ---------------------------------------------------------------- video I/O
def ffmpeg_exe():
    exe = shutil.which("ffmpeg")
    if exe: return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        sys.exit("ffmpeg not found: install it or `pip install imageio-ffmpeg`")


FFMPEG = None


def duration(video):
    r = subprocess.run([FFMPEG, "-i", str(video)], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", r.stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


def grab(video, t, dur, out):
    """One JPEG at time t (clamped to the last frame), long side 768, JPEG quality 3."""
    tt = min(t, max(dur - 0.04, 0))
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{tt:.3f}", "-i", str(video), "-frames:v", "1",
                    "-vf", f"scale='if(gt(iw,ih),{LONG_SIDE},-2)':'if(gt(iw,ih),-2,{LONG_SIDE})'",
                    "-q:v", "3", str(out)])
    return out.exists()


# ---------------------------------------------------------------- frame selection
def pick(lst, n):
    """n items evenly spaced over lst, first item included."""
    if len(lst) <= n: return list(lst)
    step = len(lst) / n
    return [lst[int(i * step)] for i in range(n)]


def select_times(clip):
    """Reference frames to compare: list of (t, reference frame path relative to --data)."""
    return pick([(f["t"], f["file"]) for f in clip["frames"]], MAX_FRAMES)


# ---------------------------------------------------------------- metrics
class Scorer:
    def __init__(self, dinov2, clip, device):
        import torch
        from transformers import AutoModel, AutoImageProcessor, CLIPModel, CLIPProcessor
        from skimage.metrics import structural_similarity
        self.torch, self.ssim_fn = torch, structural_similarity
        self.dev = device or ("cuda" if torch.cuda.is_available() else "cpu")
        half = self.dev.startswith("cuda")
        self.dp = AutoImageProcessor.from_pretrained(dinov2)
        self.dm = AutoModel.from_pretrained(dinov2).to(self.dev).eval()
        self.cp = CLIPProcessor.from_pretrained(clip)
        self.cm = CLIPModel.from_pretrained(clip).to(self.dev).eval()
        if half: self.dm, self.cm = self.dm.half(), self.cm.half()
        self.half = half

    def _emb(self, imgs):
        torch = self.torch
        with torch.no_grad():
            x = self.dp(images=imgs, return_tensors="pt")["pixel_values"].to(self.dev)
            x = x.half() if self.half else x
            d = torch.nn.functional.normalize(self.dm(pixel_values=x).last_hidden_state[:, 0].float(), dim=-1)
            y = self.cp(images=imgs, return_tensors="pt")["pixel_values"].to(self.dev)
            y = y.half() if self.half else y
            c = self.cm.visual_projection(self.cm.vision_model(pixel_values=y).pooler_output)
            c = torch.nn.functional.normalize(c.float(), dim=-1)
        return d.cpu(), c.cpu()

    def _ssim(self, a, b):
        A = np.asarray(a.convert("L").resize((256, 256)), dtype=np.float32)
        B = np.asarray(b.convert("L").resize((256, 256)), dtype=np.float32)
        return float(self.ssim_fn(A, B, data_range=255))

    def __call__(self, cand, ref):
        da, ca = self._emb(cand); db, cb = self._emb(ref)
        return dict(ssim=float(np.mean([self._ssim(x, y) for x, y in zip(cand, ref)])),
                    dino=float((da * db).sum(-1).mean()), clip=float((ca * cb).sum(-1).mean()), n=len(cand))


# ---------------------------------------------------------------- main
def find_video(pred, cid):
    for p in (pred / f"{cid}.mp4", pred / cid / "out.mp4"):
        if p.is_file() and p.stat().st_size > 0: return p
    return None


def main():
    global FFMPEG
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pred", required=True, type=Path, help="folder of rendered candidate videos")
    ap.add_argument("--data", type=Path, help="local copy of the dataset (default: download from Hugging Face)")
    ap.add_argument("--out", type=Path, help="per-clip results (.jsonl, default results/<pred name>_objective.jsonl); a summary .json is written next to it")
    ap.add_argument("--dinov2", default="facebook/dinov2-base")
    ap.add_argument("--clip", default="openai/clip-vit-large-patch14")
    ap.add_argument("--device", default=None)
    ap.add_argument("--clips", nargs="*", help="only these clip ids (for a quick check)")
    a = ap.parse_args()
    FFMPEG = ffmpeg_exe()
    if a.data is None:
        from huggingface_hub import snapshot_download
        a.data = Path(snapshot_download(DATASET, repo_type="dataset",
                                        allow_patterns=["data/reconstruction.jsonl", "frames/**"]))
    if a.out is None:
        a.out = Path("results") / f"{a.pred.resolve().name}_objective.jsonl"

    clips = [json.loads(l) for l in open(a.data / "data" / "reconstruction.jsonl")]
    if a.clips: clips = [c for c in clips if c["clip_id"] in set(a.clips)]
    done = {}
    if a.out.exists():   # resume: keep scored clips, retry missing or unreadable ones
        for l in open(a.out):
            r = json.loads(l); done[r["clip_id"]] = r
    a.out.parent.mkdir(parents=True, exist_ok=True)
    scorer = None
    t0 = time.time()
    with open(a.out, "a") as f, tempfile.TemporaryDirectory() as tmp:
        for k, c in enumerate(clips):
            cid = c["clip_id"]
            if done.get(cid, {}).get("status") == "ok": continue
            v = find_video(a.pred, cid)
            if v is None:
                r = dict(clip_id=cid, status="fail", ssim=0.0, dino=0.0, clip=0.0, n=0)
            else:
                dur = duration(v); cand, ref = [], []
                for i, (t, rp) in enumerate(select_times(c)):
                    out = Path(tmp) / f"{cid}_{i:02d}.jpg"
                    if grab(v, t, dur, out) and (a.data / rp).is_file():
                        cand.append(Image.open(out).convert("RGB")); ref.append(Image.open(a.data / rp).convert("RGB"))
                if not cand:
                    r = dict(clip_id=cid, status="no_frames", ssim=0.0, dino=0.0, clip=0.0, n=0)
                else:
                    scorer = scorer or Scorer(a.dinov2, a.clip, a.device)
                    r = dict(clip_id=cid, status="ok", **scorer(cand, ref))
            f.write(json.dumps(r) + "\n"); f.flush(); done[cid] = r
            if (k + 1) % 20 == 0: print(f"{k + 1}/{len(clips)} clips, {time.time() - t0:.0f}s", flush=True)

    rows = [done[c["clip_id"]] for c in clips if c["clip_id"] in done]
    scored = rows
    summary = dict(clips=len(clips), scored=len(scored),
                   failures=sum(r["status"] == "fail" for r in rows),
                   no_frames=sum(r["status"] == "no_frames" for r in rows),
                   **{m: round(100 * float(np.mean([r[m] for r in scored])), 2) if scored else None
                      for m in ("ssim", "dino", "clip")})
    json.dump(summary, open(a.out.with_suffix(".summary.json"), "w"), indent=1)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
