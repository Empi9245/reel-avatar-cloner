"""Reusable CLI toolkit for cloning Reels/TikToks with AI avatar @Eva, zero-halo LaMa + 4-DOF B-roll cleaning, and Italian captions."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import tempfile
import urllib.request
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


SKILL_DIR = Path(__file__).resolve().parent.parent
RESOURCES_DIR = SKILL_DIR / "resources"


def _find_system_bold_font(candidates: tuple[str, ...]) -> str:
    for p in candidates:
        if Path(p).is_file():
            return p
    return ""


DEFAULT_FONT = _find_system_bold_font((
    "C:/Windows/Fonts/segoeuib.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
))
ARIAL_BOLD = _find_system_bold_font((
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
))
LAMA_ONNX_URL = "https://huggingface.co/Carve/LaMa-ONNX/resolve/main/lama_fp32.onnx"
DEFAULT_LAMA_PATHS = [
    Path.home() / ".cache" / "reel-avatar-cloner" / "lama_fp32.onnx",
]
RNG = np.random.default_rng(2026)


class LaMaInpainter:
    """Lazy-loaded FP32 LaMa ONNX neural inpainter (zero-halo local UI/background reconstruction)."""

    _instance: LaMaInpainter | None = None

    def __init__(self, model_path: Path | None = None) -> None:
        try:
            import onnxruntime as ort
        except ImportError as exc:
            raise RuntimeError(
                "onnxruntime is required for neural zero-halo cleaning. Install via: pip install onnxruntime-directml (or onnxruntime)"
            ) from exc

        resolved = self._resolve_model_path(model_path)
        self.model_path = resolved
        self.ort = ort

        opts = ort.SessionOptions()
        opts.log_severity_level = 3
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        n_cpus = os.cpu_count() or 8
        opts.intra_op_num_threads = min(8, n_cpus) if n_cpus >= 8 else max(2, n_cpus)
        opts.inter_op_num_threads = 1

        avail = ort.get_available_providers()
        pref_env = os.environ.get("REEL_CLONER_LAMA_PROVIDER", "auto").strip().lower()
        candidates: list[str] = []
        if pref_env == "dml" and "DmlExecutionProvider" in avail:
            candidates = ["DmlExecutionProvider", "CPUExecutionProvider"]
        elif pref_env == "cpu":
            candidates = ["CPUExecutionProvider"]
        else:
            # Carve/LaMa-ONNX Fourier rfftn MatMul hits DML parameter limits on some drivers; probe cleanly and fallback to CPU.
            if "DmlExecutionProvider" in avail:
                candidates.append("DmlExecutionProvider")
            candidates.append("CPUExecutionProvider")

        self.session = None
        self.provider = ""
        for prov in candidates:
            try:
                p_opts = opts
                if prov == "DmlExecutionProvider":
                    p_opts = ort.SessionOptions()
                    p_opts.log_severity_level = 3
                    p_opts.enable_mem_pattern = False
                sess = ort.InferenceSession(str(resolved), sess_options=p_opts, providers=[prov])
                in_names = [i.name for i in sess.get_inputs()]
                test_img = np.zeros((1, 3, 512, 512), dtype=np.float32)
                test_msk = np.zeros((1, 1, 512, 512), dtype=np.float32)
                test_msk[:, :, 240:272, 240:272] = 1.0
                out = sess.run(None, {in_names[0]: test_img, in_names[1]: test_msk})[0]
                if np.isfinite(out).all():
                    self.session = sess
                    self.provider = prov
                    self.input_names = in_names
                    break
            except Exception:
                continue

        if self.session is None:
            raise RuntimeError(f"Could not initialize ONNX Runtime session for {resolved} with providers {candidates}")

    @classmethod
    def get_instance(cls) -> LaMaInpainter:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def is_available(cls) -> bool:
        try:
            import onnxruntime  # noqa: F401
            return True
        except ImportError:
            return False

    @staticmethod
    def _resolve_model_path(explicit: Path | None) -> Path:
        env_p = os.environ.get("REEL_CLONER_LAMA_ONNX")
        if explicit and explicit.is_file():
            return explicit
        if env_p and Path(env_p).is_file():
            return Path(env_p)
        for cand in DEFAULT_LAMA_PATHS:
            if cand.is_file() and cand.stat().st_size > 150_000_000:
                return cand
        target = DEFAULT_LAMA_PATHS[-1]
        target.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloading Carve/LaMa-ONNX lama_fp32.onnx (~198 MB) -> {target} ...")
        urllib.request.urlretrieve(LAMA_ONNX_URL, str(target))
        return target

    @staticmethod
    def _estimate_ring_grain(crop_bgr_f: np.ndarray, mask_u8: np.ndarray) -> float:
        ring = (cv2.dilate(mask_u8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))) > 0) & (mask_u8 == 0)
        if np.sum(ring) < 60:
            return 1.2
        hp = crop_bgr_f - cv2.GaussianBlur(crop_bgr_f, (3, 3), 0.8)
        vals = hp[ring]
        med = np.median(vals, axis=0)
        mad = float(np.median(np.abs(vals - med)))
        return float(np.clip(1.4826 * mad, 0.65, 2.8))

    def inpaint_roi(
        self,
        bgr: np.ndarray,
        mask: np.ndarray,
        pad_context: int = 64,
        feather_px: int = 2,
        match_grain: bool = True,
    ) -> np.ndarray:
        """Inpaint masked region via 1:1 square FP32 LaMa crop + local grain match + tight feather."""
        ys, xs = np.where(mask > 0)
        if len(ys) == 0:
            return bgr

        h, w = bgr.shape[:2]
        y0, y1 = int(ys.min()), int(ys.max())
        x0, x1 = int(xs.min()), int(xs.max())
        mh, mw = y1 - y0 + 1, x1 - x0 + 1
        cx = (x0 + x1) // 2
        cy = (y0 + y1) // 2

        side = max(512, max(mw + pad_context, mh + pad_context * 2))
        if side % 2 == 1:
            side += 1
        half = side // 2
        sx0, sy0 = cx - half, cy - half
        sx1, sy1 = sx0 + side, sy0 + side

        pad_l = max(0, -sx0)
        pad_t = max(0, -sy0)
        pad_r = max(0, sx1 - w)
        pad_b = max(0, sy1 - h)
        if pad_l or pad_t or pad_r or pad_b:
            padded_img = cv2.copyMakeBorder(bgr, pad_t, pad_b, pad_l, pad_r, cv2.BORDER_REFLECT_101)
            padded_msk = cv2.copyMakeBorder((mask > 0).astype(np.uint8) * 255, pad_t, pad_b, pad_l, pad_r, cv2.BORDER_CONSTANT, value=0)
            crop_bgr = padded_img[sy0 + pad_t : sy1 + pad_t, sx0 + pad_l : sx1 + pad_l]
            crop_msk = padded_msk[sy0 + pad_t : sy1 + pad_t, sx0 + pad_l : sx1 + pad_l]
        else:
            crop_bgr = bgr[sy0:sy1, sx0:sx1]
            crop_msk = ((mask[sy0:sy1, sx0:sx1] > 0).astype(np.uint8)) * 255

        crop_rgb = crop_bgr[:, :, ::-1].astype(np.float32) / 255.0
        if side != 512:
            img_512 = cv2.resize(crop_rgb, (512, 512), interpolation=cv2.INTER_AREA)
            msk_512_u8 = cv2.resize(crop_msk, (512, 512), interpolation=cv2.INTER_NEAREST)
            # Protect 1px thin borders from sub-pixel downscale dropout before LaMa sees the mask
            msk_512_u8 = cv2.dilate(msk_512_u8, np.ones((3, 3), dtype=np.uint8), iterations=1)
        else:
            img_512 = crop_rgb
            msk_512_u8 = crop_msk

        msk_512 = (msk_512_u8 > 127).astype(np.float32)
        in_img = np.transpose(img_512, (2, 0, 1))[None, ...].astype(np.float32)
        in_msk = msk_512[None, None, ...].astype(np.float32)
        # Ensure downsampled stroke/text pixels inside mask never leak into encoder features
        in_img = in_img * (1.0 - in_msk)

        pred = self.session.run(None, {self.input_names[0]: in_img, self.input_names[1]: in_msk})[0]
        pred_rgb = np.transpose(pred[0], (1, 2, 0))
        # Carve/LaMa-ONNX returns [0..255] floats; normalize automatically if a variant returns [0..1]
        if float(pred_rgb.max()) <= 1.5 and float(pred_rgb.min()) >= -0.2:
            pred_rgb = pred_rgb * 255.0
        pred_bgr = np.clip(pred_rgb[:, :, ::-1], 0.0, 255.0).astype(np.float32)
        if side != 512:
            pred_bgr = cv2.resize(pred_bgr, (side, side), interpolation=cv2.INTER_LANCZOS4)

        crop_bgr_f = crop_bgr.astype(np.float32)
        if match_grain:
            sigma = self._estimate_ring_grain(crop_bgr_f, crop_msk)
            pred_bgr = np.clip(pred_bgr + RNG.normal(0.0, sigma, pred_bgr.shape).astype(np.float32), 0.0, 255.0)

        fk = max(3, int(feather_px) * 2 + 1)
        alpha = cv2.GaussianBlur((crop_msk > 0).astype(np.float32), (fk, fk), max(0.7, feather_px * 0.45))[:, :, None]
        comp = np.clip(crop_bgr_f * (1.0 - alpha) + pred_bgr * alpha, 0.0, 255.0).astype(np.uint8)

        out = bgr.copy()
        vx0, vy0 = max(0, sx0), max(0, sy0)
        vx1, vy1 = min(w, sx1), min(h, sy1)
        out[vy0:vy1, vx0:vx1] = comp[vy0 - sy0 : vy1 - sy0, vx0 - sx0 : vx1 - sx0]
        return out


def probe_video(video_path: Path) -> dict:
    """Return video resolution, fps, duration, and stream types via ffprobe."""
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(video_path),
        ],
        text=True,
    )
    return json.loads(out)


def scan_frame_diffs(src: Path, fps: float) -> list[dict]:
    """Detect subtle screen-to-screen cuts, whip-pan transitions, and top-pill updates via OpenCV diffs."""
    cap = cv2.VideoCapture(str(src))
    prev: np.ndarray | None = None
    events: list[dict] = []
    idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        h, w = frame.shape[:2]
        if prev is not None:
            f32 = frame.astype(np.float32)
            p32 = prev.astype(np.float32)
            full_diff = float(np.mean(np.abs(f32 - p32)))
            top_diff = float(np.mean(np.abs(f32[: int(h * 0.25), int(w * 0.1) : int(w * 0.9)] - p32[: int(h * 0.25), int(w * 0.1) : int(w * 0.9)])))
            mid_diff = float(np.mean(np.abs(f32[int(h * 0.35) : int(h * 0.7), int(w * 0.08) : int(w * 0.92)] - p32[int(h * 0.35) : int(h * 0.7), int(w * 0.08) : int(w * 0.92)])))
            if full_diff > 12.0 or top_diff > 8.0 or mid_diff > 15.0:
                events.append(
                    {
                        "frame_1based": idx + 1,
                        "time_s": round(idx / max(1.0, fps), 4),
                        "full_diff": round(full_diff, 2),
                        "top_diff": round(top_diff, 2),
                        "mid_diff": round(mid_diff, 2),
                    }
                )
        prev = frame
        idx += 1
    cap.release()
    return events


def cmd_analyze(args: argparse.Namespace) -> None:
    """Detect scene cuts + subtle frame diffs, extract representative keyframes, and separate audio track."""
    src = Path(args.video)
    workdir = Path(args.workdir)
    frames_dir = workdir / "frames_raw"
    clips_dir = workdir / "clips"
    frames_dir.mkdir(parents=True, exist_ok=True)
    clips_dir.mkdir(parents=True, exist_ok=True)

    meta = probe_video(src)
    duration = float(meta["format"]["duration"])
    vstream = next(s for s in meta["streams"] if s["codec_type"] == "video")
    num, den = (int(x) for x in vstream["r_frame_rate"].split("/"))
    fps = num / max(1, den)
    print(f"Video: {vstream['width']}x{vstream['height']} @ {fps:.3f}fps, duration={duration:.3f}s")

    proc = subprocess.run(
        [
            "ffmpeg",
            "-i",
            str(src),
            "-vf",
            f"select='gt(scene,{args.threshold})',showinfo",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
    )
    cuts = [0.0]
    for line in proc.stderr.splitlines():
        m = re.search(r"pts_time:([0-9.]+)", line)
        if m:
            t = float(m.group(1))
            if t - cuts[-1] > 0.35:
                cuts.append(round(t, 4))
    cuts.append(round(duration, 4))
    print("FFmpeg scene cuts:", cuts)

    diff_events = scan_frame_diffs(src, fps)
    print(f"OpenCV diff events (>threshold): {len(diff_events)} recorded in analysis.json")

    for idx in range(len(cuts) - 1):
        t0, t1 = cuts[idx], cuts[idx + 1]
        mid = round((t0 + t1) / 2.0, 3)
        out_png = frames_dir / f"scene_{idx + 1:02d}_{t0:.2f}s.png"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", str(mid), "-i", str(src), "-frames:v", "1", str(out_png)],
            check=True,
            stderr=subprocess.DEVNULL,
        )

    has_audio = any(s["codec_type"] == "audio" for s in meta["streams"])
    if has_audio:
        audio_out = clips_dir / "audio_originale.mp3"
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(src), "-vn", "-c:a", "libmp3lame", "-q:a", "2", str(audio_out)],
            check=True,
            stderr=subprocess.DEVNULL,
        )
        print("Extracted audio guide:", audio_out)

    (workdir / "analysis.json").write_text(
        json.dumps(
            {
                "source": str(src),
                "width": int(vstream["width"]),
                "height": int(vstream["height"]),
                "fps": round(fps, 4),
                "duration": duration,
                "cuts": cuts,
                "diff_events": diff_events,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Keyframes & analysis.json saved to {workdir}")


def cmd_split(args: argparse.Namespace) -> None:
    """Split video into mute (`-an`), frame-accurate MP4 segments normalized cleanly at the requested ranges."""
    src = Path(args.video)
    clips_dir = Path(args.workdir) / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    meta = probe_video(src)
    duration = float(meta["format"]["duration"])

    parts = [p.strip() for p in args.cuts.split(",") if p.strip()]
    for idx, spec in enumerate(parts, start=1):
        start_s, end_s = spec.split(":")
        t0 = float(start_s)
        t1 = duration if end_s.lower() == "end" else float(end_s)
        out_mp4 = clips_dir / f"parte{idx}_ref_raw.mp4"
        cmd = ["ffmpeg", "-y", "-ss", f"{t0:.4f}", "-to", f"{t1:.4f}", "-i", str(src)]
        if args.scale:
            w, h = args.scale.split("x")
            cmd.extend(["-vf", f"scale={w}:{h}:flags=lanczos,fps=30"])
        cmd.extend(["-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-an", str(out_mp4)])
        subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)
        print(f"Split mute clip: {out_mp4} ({t0:.2f}s -> {t1:.2f}s)")


def dilate_ellipse(mask: np.ndarray, rx: int, ry: int) -> np.ndarray:
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * rx + 1, 2 * ry + 1))
    return cv2.dilate(mask, k)


def rounded_rect_mask(shape: tuple[int, int], rect: tuple[int, int, int, int], radius: int = 18) -> np.ndarray:
    """Draw a filled rounded-rectangle mask in grayscale uint8."""
    h, w = shape
    x1, y1, x2, y2 = rect
    mask = np.zeros((h, w), dtype=np.uint8)
    r = min(radius, (x2 - x1) // 2, (y2 - y1) // 2)
    cv2.rectangle(mask, (x1 + r, y1), (x2 - r, y2), 255, -1)
    cv2.rectangle(mask, (x1, y1 + r), (x2, y2 - r), 255, -1)
    for cx, cy in ((x1 + r, y1 + r), (x2 - r, y1 + r), (x1 + r, y2 - r), (x2 - r, y2 - r)):
        cv2.circle(mask, (cx, cy), r, 255, -1)
    return mask


def build_letter_silhouette_mask(
    bgr: np.ndarray,
    box: tuple[int, int, int, int],
    white_thresh: int = 165,
    diff_thresh: int = 60,
    emoji_x_min: int | None = None,
    emoji_mode: str = "none",
    dilate_px: int = 7,
    max_y: int | None = None,
    extra_circle: tuple[int, int, int] | None = None,
) -> np.ndarray:
    """Create a tight silhouette mask hugging white outlined letters, dark strokes, and emojis."""
    h, w = bgr.shape[:2]
    x0, y0, x1, y1 = box
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(w, x1), min(h, y1)
    roi = bgr[y0:y1, x0:x1]
    b, g, r = roi[:, :, 0].astype(np.int16), roi[:, :, 1].astype(np.int16), roi[:, :, 2].astype(np.int16)
    mn = np.minimum(np.minimum(r, g), b)
    mx = np.maximum(np.maximum(r, g), b)
    diff = mx - mn

    roi_mask = (mn > white_thresh) & (diff < diff_thresh)

    if emoji_x_min is not None and emoji_x_min < x1:
        ex0 = max(0, emoji_x_min - x0)
        sub_r, sub_g, sub_b = r[:, ex0:], g[:, ex0:], b[:, ex0:]
        sub_mn, sub_mx = mn[:, ex0:], mx[:, ex0:]
        if emoji_mode == "skulls":
            roi_mask[:, ex0:] |= sub_mn > 125
        elif emoji_mode == "crying":
            roi_mask[:, ex0:] |= (
                ((sub_g - sub_b) > 30)
                | ((sub_b - sub_r) > 45)
                | ((sub_mn > 160) & (sub_mx - sub_mn < 50))
            )

    full_mask = np.zeros((h, w), dtype=np.uint8)
    full_mask[y0:y1, x0:x1] = roi_mask.astype(np.uint8) * 255

    if dilate_px > 0:
        k = dilate_px * 2 + 1
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        full_mask = cv2.dilate(full_mask, kernel)

    if extra_circle is not None:
        cx, cy, rad = extra_circle
        cv2.circle(full_mask, (cx, cy), rad, 255, -1)

    if max_y is not None:
        full_mask[max_y:, :] = 0
    return full_mask


def telea_inpaint_with_grain(bgr: np.ndarray, mask: np.ndarray, radius: int = 5, grain_sigma: float = 1.3) -> np.ndarray:
    """Inpaint masked silhouettes via OpenCV Telea and restore subtle sensor grain inside the mask."""
    if not np.any(mask):
        return bgr
    inpainted = cv2.inpaint(bgr, mask, inpaintRadius=radius, flags=cv2.INPAINT_TELEA)
    if grain_sigma > 0:
        noise = RNG.normal(0.0, grain_sigma, size=bgr.shape).astype(np.float32)
        m = (mask > 0)[:, :, None]
        noisy = np.clip(inpainted.astype(np.float32) + noise, 0, 255).astype(np.uint8)
        inpainted = np.where(m, noisy, inpainted)
    return inpainted


def get_temporal_text_core(
    frames: list[np.ndarray],
    s0: int,
    e0: int,
    boxes: list[tuple[int, int, int, int]],
    white_thresh: int = 170,
    include_dark_stroke: bool = False,
    stroke_px: int = 7,
    stroke_thresh: int = 68,
    emoji_boxes: list[tuple[int, int, int, int]] | None = None,
    emoji_std_thresh: float = 18.0,
) -> np.ndarray:
    """Detect static temporal-invariant bright text cores, optional dark strokes, and emojis across [s0..e0]."""
    h, w = frames[0].shape[:2]
    full = np.zeros((h, w), dtype=np.uint8)
    for x1, y1, x2, y2 in boxes:
        x1, y1, x2, y2 = max(0, x1), max(0, y1), min(w, x2), min(h, y2)
        stack = np.stack([frames[i][y1:y2, x1:x2] for i in range(s0, e0 + 1)], axis=0)
        min_bgr = np.min(stack, axis=0)
        white = (np.min(min_bgr, axis=2) > white_thresh).astype(np.uint8) * 255
        if include_dark_stroke and np.any(white):
            max_bgr = np.max(stack, axis=0)
            k = stroke_px * 2 + 1
            near_white = cv2.dilate(white, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) > 0
            dark_stroke = (np.max(max_bgr, axis=2) < stroke_thresh) & near_white
            white = np.where(dark_stroke, 255, white).astype(np.uint8)
        full[y1:y2, x1:x2] |= white

    if emoji_boxes:
        for ex1, ey1, ex2, ey2 in emoji_boxes:
            ex1, ey1, ex2, ey2 = max(0, ex1), max(0, ey1), min(w, ex2), min(h, ey2)
            st = np.stack([frames[i][ey1:ey2, ex1:ex2] for i in range(s0, e0 + 1)], axis=0).astype(np.float32)
            std_map = np.mean(np.std(st, axis=0), axis=2)
            med = np.median(st, axis=0)
            b, g, r = med[:, :, 0], med[:, :, 1], med[:, :, 2]
            sat = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
            mn = np.minimum(np.minimum(r, g), b)
            raw_emo = ((std_map < emoji_std_thresh) & ((sat > 32) | (mn > 155))).astype(np.uint8)
            num_l, lbl, stats, _ = cv2.connectedComponentsWithStats(raw_emo, 8)
            emo_clean = np.zeros_like(raw_emo)
            for k in range(1, num_l):
                if stats[k, cv2.CC_STAT_AREA] >= 12:
                    emo_clean[lbl == k] = 255
            if include_dark_stroke and np.any(emo_clean):
                max_bgr = np.max(st, axis=0)
                k_sz = stroke_px * 2 + 1
                near_emo = cv2.dilate(emo_clean, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k_sz, k_sz))) > 0
                dark_emo = (np.max(max_bgr, axis=2) < stroke_thresh) & near_emo
                emo_clean = np.where(dark_emo, 255, emo_clean).astype(np.uint8)
            full[ey1:ey2, ex1:ex2] |= emo_clean
    return full


def get_temporal_white_core(
    frames: list[np.ndarray],
    s0: int,
    e0: int,
    boxes: list[tuple[int, int, int, int]],
    white_thresh: int = 170,
) -> np.ndarray:
    """Backward-compatible wrapper for static white glyph detection across [s0..e0]."""
    return get_temporal_text_core(frames, s0, e0, boxes, white_thresh=white_thresh)


def build_tight_text_mask(
    frames: list[np.ndarray],
    s0: int,
    e0: int,
    boxes: list[tuple[int, int, int, int]],
    white_thresh: int = 158,
    diff_thresh: int = 56,
    static_std_thresh: float = 36.0,
    static_check: bool = True,
    outline_px: int = 9,
    emoji_boxes: list[tuple[int, int, int, int]] | None = None,
    emoji_std_thresh: float = 13.0,
    emoji_dilate_px: int = 7,
    min_y: int | None = None,
    max_y: int | None = None,
) -> np.ndarray:
    """Build a single-dilation silhouette mask around white glyphs + strictly frozen emojis (swallows full dark stroke)."""
    h, w = frames[0].shape[:2]
    white_core = np.zeros((h, w), dtype=np.uint8)
    for x1, y1, x2, y2 in boxes:
        x1, y1, x2, y2 = max(0, x1), max(0, y1), min(w, x2), min(h, y2)
        if x2 <= x1 or y2 <= y1:
            continue
        stack = np.stack([frames[i][y1:y2, x1:x2] for i in range(s0, e0 + 1)], axis=0)
        mn_ch = np.min(stack, axis=3)
        # Use 65th percentile across time so fade-in or finger occlusions never drop apostrophes/glyph segments
        core_mn = np.percentile(mn_ch, 65, axis=0) if e0 > s0 else mn_ch[0].astype(np.float32)
        med_bgr = np.median(stack, axis=0)
        med_diff = np.max(med_bgr, axis=2) - np.min(med_bgr, axis=2)
        is_white = (core_mn > white_thresh) & (med_diff < diff_thresh)
        if static_check and (e0 > s0):
            # Evaluate stability over brighter frames only (p25..p100) so passing hands don't mask out glyphs
            std_map = np.mean(np.std(stack.astype(np.float32), axis=0), axis=2)
            # Only reject if luminance is NOT consistently white in >=55% of frames
            frac_white = np.mean(mn_ch > white_thresh, axis=0)
            is_white &= (std_map < static_std_thresh) | (frac_white >= 0.55)

        raw_u8 = is_white.astype(np.uint8) * 255
        # Keep small punctuation (apostrophes, dots, exclamation points >= 3px) and close tiny AA gaps
        num_l, lbl, stats, _ = cv2.connectedComponentsWithStats(raw_u8, 8)
        clean_roi = np.zeros_like(raw_u8)
        for k in range(1, num_l):
            if stats[k, cv2.CC_STAT_AREA] >= 3:
                clean_roi[lbl == k] = 255
        clean_roi = cv2.morphologyEx(clean_roi, cv2.MORPH_CLOSE, np.ones((3, 3), dtype=np.uint8))
        white_core[y1:y2, x1:x2] |= clean_roi

    text_mask = dilate_ellipse(white_core, outline_px, outline_px) if np.any(white_core) else np.zeros((h, w), dtype=np.uint8)

    if emoji_boxes:
        emo_core = np.zeros((h, w), dtype=np.uint8)
        for ex1, ey1, ex2, ey2 in emoji_boxes:
            ex1, ey1, ex2, ey2 = max(0, int(ex1)), max(0, int(ey1)), min(w, int(ex2)), min(h, int(ey2))
            if ex2 <= ex1 or ey2 <= ey1:
                continue
            st = np.stack([frames[i][ey1:ey2, ex1:ex2] for i in range(s0, e0 + 1)], axis=0).astype(np.float32)
            std_map = np.mean(np.std(st, axis=0), axis=2) if e0 > s0 else np.zeros((ey2 - ey1, ex2 - ex1), dtype=np.float32)
            med = np.median(st, axis=0)
            b_m, g_m, r_m = med[:, :, 0], med[:, :, 1], med[:, :, 2]
            sat = np.maximum(np.maximum(r_m, g_m), b_m) - np.minimum(np.minimum(r_m, g_m), b_m)
            mn = np.minimum(np.minimum(r_m, g_m), b_m)
            raw_emo = ((std_map < emoji_std_thresh) & ((sat > 30) | (mn > 150))).astype(np.uint8)
            bh, bw = raw_emo.shape
            num_l, lbl, stats, _ = cv2.connectedComponentsWithStats(raw_emo, 8)
            emo_roi = np.zeros_like(raw_emo)
            for k in range(1, num_l):
                area = int(stats[k, cv2.CC_STAT_AREA])
                if area < 25:
                    continue
                comp = lbl == k
                bx, by, cw_b, ch_b = (
                    int(stats[k, cv2.CC_STAT_LEFT]),
                    int(stats[k, cv2.CC_STAT_TOP]),
                    int(stats[k, cv2.CC_STAT_WIDTH]),
                    int(stats[k, cv2.CC_STAT_HEIGHT]),
                )
                touches_horiz_span = (bx <= 1 and (bx + cw_b) >= bw - 1)
                touches_vert_span = (by <= 1 and (by + ch_b) >= bh - 1)
                edge_band = np.zeros_like(comp)
                edge_band[:2, :] = True
                edge_band[-2:, :] = True
                edge_band[:, :2] = True
                edge_band[:, -2:] = True
                edge_ratio = float(np.sum(comp & edge_band)) / max(1, area)
                if (touches_horiz_span or touches_vert_span) and edge_ratio > 0.12:
                    continue
                if edge_ratio > 0.25:
                    continue
                emo_roi[comp] = 255
            if np.any(emo_roi):
                # Seal internal dark holes inside key/face emojis before dilating on full canvas
                emo_roi = cv2.morphologyEx(emo_roi, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
                emo_core[ey1:ey2, ex1:ex2] |= emo_roi
        if np.any(emo_core):
            text_mask |= dilate_ellipse(emo_core, emoji_dilate_px, emoji_dilate_px)

    # Seal strictly enclosed internal holes (letter counters / tight inter-line stroke pockets)
    if np.any(text_mask):
        inv_m = (text_mask == 0).astype(np.uint8)
        n_h, lbl_h, stats_h, _ = cv2.connectedComponentsWithStats(inv_m, 8)
        for k in range(1, n_h):
            if int(stats_h[k, cv2.CC_STAT_AREA]) > 600:
                continue
            lx = int(stats_h[k, cv2.CC_STAT_LEFT])
            ty = int(stats_h[k, cv2.CC_STAT_TOP])
            rw = int(stats_h[k, cv2.CC_STAT_WIDTH])
            rh = int(stats_h[k, cv2.CC_STAT_HEIGHT])
            if lx > 0 and ty > 0 and (lx + rw) < w and (ty + rh) < h:
                text_mask[lbl_h == k] = 255

    if min_y is not None:
        text_mask[: int(min_y), :] = 0
    if max_y is not None:
        text_mask[int(max_y) :, :] = 0
    return text_mask


def compute_4dof_flow(
    grays: list[np.ndarray],
    s0: int,
    e0: int,
    track_mask: np.ndarray,
) -> dict[int, np.ndarray]:
    """Compute step-by-step 4-DOF partial-affine optical flow across frame indices [s0..e0]."""
    m_step: dict[int, np.ndarray] = {}
    for i in range(s0, e0):
        pts0 = cv2.goodFeaturesToTrack(grays[i], maxCorners=500, qualityLevel=0.005, minDistance=5, mask=track_mask)
        if pts0 is None or len(pts0) < 12:
            m_step[i] = np.eye(3, dtype=np.float64)
            continue
        pts1, st, _ = cv2.calcOpticalFlowPyrLK(grays[i], grays[i + 1], pts0, None, winSize=(25, 25), maxLevel=4)
        good0 = pts0[st.flatten() == 1]
        good1 = pts1[st.flatten() == 1]
        if len(good0) < 12:
            m_step[i] = np.eye(3, dtype=np.float64)
            continue
        mat, _ = cv2.estimateAffinePartial2D(good0, good1, method=cv2.RANSAC, ransacReprojThreshold=1.5)
        m_step[i] = np.vstack([mat, [0.0, 0.0, 1.0]]) if mat is not None else np.eye(3, dtype=np.float64)
    return m_step


def chain_4dof_transform(m_step: dict[int, np.ndarray], src: int, dst: int, cy0: int = 0) -> np.ndarray:
    """Compose 2x3 affine matrix mapping coordinates from frame src into frame dst (cropped at cy0)."""
    m3 = np.eye(3, dtype=np.float64)
    if src < dst:
        for k in range(src, dst):
            m3 = m_step[k] @ m3
    elif src > dst:
        for k in range(dst, src):
            m3 = m_step[k] @ m3
        m3 = np.linalg.inv(m3)
    m_crop = m3[:2, :].copy()
    m_crop[1, 2] -= float(cy0)
    return m_crop


def horizontal_scanline_inpaint(img_f: np.ndarray, mask_bool: np.ndarray) -> np.ndarray:
    """Interpolate residual pixels strictly along horizontal scanlines to preserve crisp UI borders."""
    out = img_f.copy()
    ys, _ = np.where(mask_bool)
    if len(ys) == 0:
        return out
    for y in np.unique(ys):
        row_m = mask_bool[y]
        valid_x = np.where(~row_m)[0]
        if len(valid_x) == 0:
            continue
        missing_x = np.where(row_m)[0]
        for c in range(3):
            out[y, missing_x, c] = np.interp(missing_x, valid_x, out[y, valid_x, c])
    blurred = cv2.GaussianBlur(out, (11, 3), 2.5)
    out[mask_bool] = blurred[mask_bool]
    return out


def reconstruct_segment_temporal_4dof(
    frames: list[np.ndarray],
    grays: list[np.ndarray],
    s0: int,
    e0: int,
    core_mask: np.ndarray,
    boxes: list[tuple[int, int, int, int]],
    track_y: tuple[int, int] | None = None,
    target_rx: int = 11,
    target_ry: int = 10,
    donor_rx: int = 14,
    donor_ry: int = 13,
    min_y: int | None = None,
    max_y: int | None = None,
    force_horiz_x_lt_1based: dict[int, int] | None = None,
    fallback: str = "horiz",
    local_err_ksize: int = 41,
    local_err_scale: float = 6.5,
    max_donors: int = 24,
) -> dict[int, np.ndarray]:
    """Reconstruct text-occluded B-roll screen pixels from adjacent frames via 4-DOF affine tracking."""
    h, w = frames[0].shape[:2]
    y_box_min = min(b[1] for b in boxes)
    y_box_max = max(b[3] for b in boxes)
    cy0 = max(0, y_box_min - 75)
    cy1 = min(h, y_box_max + 75)
    ch = cy1 - cy0

    if track_y is None:
        track_y = (int(h * 0.24), int(h * 0.67))

    text_mask = dilate_ellipse(core_mask, target_rx, target_ry)
    donor_excl = dilate_ellipse(core_mask, donor_rx, donor_ry)
    if min_y is not None:
        text_mask[:min_y, :] = 0
        donor_excl[:min_y, :] = 0
    if max_y is not None:
        text_mask[max_y:, :] = 0
        donor_excl[max_y:, :] = 0

    track_base = np.zeros((h, w), dtype=np.uint8)
    track_base[track_y[0] : track_y[1], int(w * 0.05) : int(w * 0.95)] = 255
    track_mask = cv2.bitwise_and(track_base, cv2.bitwise_not(donor_excl))

    M_step = compute_4dof_flow(grays, s0, e0, track_mask)

    clean_donor_valid = cv2.GaussianBlur((donor_excl == 0).astype(np.float32), (5, 5), 1.0)
    text_mask_c = text_mask[cy0:cy1, :] > 0
    target_valid_c = (donor_excl[cy0:cy1, :] == 0).astype(np.float32)
    outer_ring_c = (dilate_ellipse(core_mask, target_rx + 5, target_ry + 5)[cy0:cy1, :] > 0) & (
        donor_excl[cy0:cy1, :] == 0
    )
    alpha_c = cv2.GaussianBlur(text_mask_c.astype(np.float32), (7, 7), 1.5)
    k_sz = max(3, int(local_err_ksize) | 1)
    k_sig = max(1.0, k_sz * 0.30)
    donor_indices = [int(v) for v in np.unique(np.linspace(s0, e0, min(max_donors, e0 - s0 + 1), dtype=int))]

    results: dict[int, np.ndarray] = {}
    for t in range(s0, e0 + 1):
        full_out = frames[t].copy()
        target_c = full_out[cy0:cy1, :].astype(np.float32)
        if fallback == "telea" and np.any(text_mask_c):
            fallback_init = cv2.inpaint(
                np.clip(target_c, 0, 255).astype(np.uint8),
                text_mask_c.astype(np.uint8) * 255,
                inpaintRadius=5,
                flags=cv2.INPAINT_TELEA,
            ).astype(np.float32)
        else:
            fallback_init = horizontal_scanline_inpaint(target_c, text_mask_c)

        acc_color = np.zeros((ch, w, 3), dtype=np.float64)
        acc_weight = np.zeros((ch, w), dtype=np.float64)

        for src in donor_indices:
            if src == t:
                continue
            M_crop = chain_4dof_transform(M_step, src, t, cy0=cy0)
            warped_bgr = cv2.warpAffine(frames[src], M_crop, (w, ch), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            warped_valid = cv2.warpAffine(
                clean_donor_valid, M_crop, (w, ch), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0
            )

            ring_valid = outer_ring_c & (warped_valid > 0.9)
            if np.sum(ring_valid) > 80:
                diff_med = np.median(target_c[ring_valid] - warped_bgr[ring_valid], axis=0)
                warped_bgr = np.clip(warped_bgr + diff_med, 0, 255)

            both_valid = target_valid_c * (warped_valid > 0.85).astype(np.float32)
            abs_diff = np.mean(np.abs(target_c - warped_bgr), axis=2) * both_valid
            local_err_num = cv2.GaussianBlur(abs_diff, (k_sz, k_sz), k_sig)
            local_err_den = cv2.GaussianBlur(both_valid, (k_sz, k_sz), k_sig) + 1e-4
            local_match_w = np.exp(-(((local_err_num / local_err_den) / float(local_err_scale)) ** 2))

            valid_w = np.clip((warped_valid - 0.75) * 4.0, 0.0, 1.0) ** 2
            temporal_w = 1.0 / (1.0 + 0.12 * abs(src - t))
            w_map = valid_w * temporal_w * local_match_w
            acc_color += warped_bgr.astype(np.float64) * w_map[:, :, None]
            acc_weight += w_map

        if force_horiz_x_lt_1based and (t + 1) in force_horiz_x_lt_1based:
            acc_weight[:, : int(force_horiz_x_lt_1based[t + 1])] = 0.0

        has_donor = acc_weight > 0.02
        donor_rgb = np.where(has_donor[:, :, None], acc_color / np.maximum(acc_weight[:, :, None], 1e-4), fallback_init)
        donor_conf = np.clip(acc_weight / 0.12, 0.0, 1.0)[:, :, None]
        prelim = donor_conf * donor_rgb + (1.0 - donor_conf) * fallback_init
        prelim = np.clip(prelim + RNG.normal(0.0, 1.15, prelim.shape).astype(np.float32), 0, 255)

        blended_c = target_c * (1.0 - alpha_c[:, :, None]) + prelim * alpha_c[:, :, None]
        full_out[cy0:cy1, :] = np.clip(blended_c, 0, 255).astype(np.uint8)
        results[t] = full_out
    return results


def clean_segment_lama(
    frames: list[np.ndarray],
    s0: int,
    e0: int,
    text_mask: np.ndarray,
    *,
    pad_context: int = 64,
    feather_px: int = 2,
    match_grain: bool = True,
    temporal_smooth: bool = True,
) -> dict[int, np.ndarray]:
    """Neural per-frame LaMa FP32 cleanup for scrolling UIs, fingers crossing text, and static docks/keyboards."""
    lama = LaMaInpainter.get_instance()
    results: dict[int, np.ndarray] = {}
    if not np.any(text_mask):
        for t in range(s0, e0 + 1):
            results[t] = frames[t].copy()
        return results

    ys, xs = np.where(text_mask > 0)
    h, w = frames[0].shape[:2]
    ry0, ry1 = max(0, int(ys.min()) - 18), min(h, int(ys.max()) + 19)
    rx0, rx1 = max(0, int(xs.min()) - 18), min(w, int(xs.max()) + 19)
    ring_m = (dilate_ellipse(text_mask[ry0:ry1, rx0:rx1], 14, 14) > 0) & (text_mask[ry0:ry1, rx0:rx1] == 0)
    mask_bool = text_mask[ry0:ry1, rx0:rx1] > 0

    prev_src_roi: np.ndarray | None = None
    prev_out_roi: np.ndarray | None = None

    total_seg = e0 - s0 + 1
    for step_i, t in enumerate(range(s0, e0 + 1), start=1):
        if step_i == 1 or step_i % 25 == 0 or step_i == total_seg:
            print(f"    [lama] frame {t + 1} ({step_i}/{total_seg})", flush=True)
        out_t = lama.inpaint_roi(
            frames[t],
            text_mask,
            pad_context=pad_context,
            feather_px=feather_px,
            match_grain=match_grain,
        )
        if temporal_smooth and prev_src_roi is not None and prev_out_roi is not None and np.any(ring_m):
            cur_src_roi = frames[t][ry0:ry1, rx0:rx1].astype(np.float32)
            cur_out_roi = out_t[ry0:ry1, rx0:rx1].astype(np.float32)
            diff_ring = np.mean(np.abs(cur_src_roi - prev_src_roi), axis=2) * ring_m.astype(np.float32)
            blur_diff = cv2.GaussianBlur(diff_ring, (25, 25), 8.0) / (cv2.GaussianBlur(ring_m.astype(np.float32), (25, 25), 8.0) + 1e-4)
            # Only stabilize pixels where surrounding unoccluded border remained static (zero ghosting on hands/scrolls!)
            static_w = np.where(mask_bool, np.clip(1.0 - (blur_diff - 2.0) / 4.0, 0.0, 0.25), 0.0)[:, :, None]
            stabilized = np.clip(cur_out_roi * (1.0 - static_w) + prev_out_roi * static_w, 0, 255).astype(np.uint8)
            out_t[ry0:ry1, rx0:rx1] = stabilized
        prev_src_roi = frames[t][ry0:ry1, rx0:rx1].astype(np.float32)
        prev_out_roi = out_t[ry0:ry1, rx0:rx1].astype(np.float32)
        results[t] = out_t
    return results


def reconstruct_segment_lama_hybrid(
    frames: list[np.ndarray],
    grays: list[np.ndarray],
    s0: int,
    e0: int,
    text_mask: np.ndarray,
    boxes: list[tuple[int, int, int, int]],
    *,
    track_y: tuple[int, int] | None = None,
    donor_margin: int = 6,
    local_err_ksize: int = 15,
    local_err_scale: float = 2.5,
    ring_diff_max: float = 10.0,
    max_donors: int = 24,
    pad_context: int = 64,
    feather_px: int = 2,
) -> dict[int, np.ndarray]:
    """Recover true screen pixels via 4-DOF flow where unoccluded donors exist, then neural LaMa fill for the rest."""
    h, w = frames[0].shape[:2]
    all_y0 = [b[1] for b in boxes]
    all_y1 = [b[3] for b in boxes]
    ys, _ = np.where(text_mask > 0)
    if len(ys):
        all_y0.append(int(ys.min()))
        all_y1.append(int(ys.max()) + 1)
    cy0 = max(0, min(all_y0) - 75)
    cy1 = min(h, max(all_y1) + 75)
    ch = cy1 - cy0

    if track_y is None:
        track_y = (int(h * 0.24), int(h * 0.67))

    donor_excl = dilate_ellipse(text_mask, donor_margin, donor_margin)
    track_base = np.zeros((h, w), dtype=np.uint8)
    track_base[track_y[0] : track_y[1], int(w * 0.05) : int(w * 0.95)] = 255
    track_mask = cv2.bitwise_and(track_base, cv2.bitwise_not(donor_excl))

    M_step = compute_4dof_flow(grays, s0, e0, track_mask)

    clean_donor_valid = cv2.GaussianBlur((donor_excl == 0).astype(np.float32), (5, 5), 1.0)
    text_mask_c = text_mask[cy0:cy1, :] > 0
    target_valid_c = (donor_excl[cy0:cy1, :] == 0).astype(np.float32)
    ring_rad = donor_margin + 5
    outer_ring_c = (dilate_ellipse(text_mask, ring_rad, ring_rad)[cy0:cy1, :] > 0) & (donor_excl[cy0:cy1, :] == 0)
    k_sz = max(3, int(local_err_ksize) | 1)
    k_sig = max(1.0, k_sz * 0.30)
    donor_indices = [int(v) for v in np.unique(np.linspace(s0, e0, min(max_donors, e0 - s0 + 1), dtype=int))]

    lama = LaMaInpainter.get_instance()
    results: dict[int, np.ndarray] = {}
    fk = max(3, int(feather_px) * 2 + 1)
    alpha_c = cv2.GaussianBlur(text_mask_c.astype(np.float32), (fk, fk), max(0.7, feather_px * 0.45))[:, :, None]

    total_seg = e0 - s0 + 1
    for step_i, t in enumerate(range(s0, e0 + 1), start=1):
        if step_i == 1 or step_i % 25 == 0 or step_i == total_seg:
            print(f"    [lama_hybrid] frame {t + 1} ({step_i}/{total_seg})", flush=True)
        full_out = frames[t].copy()
        target_c = full_out[cy0:cy1, :].astype(np.float32)

        acc_color = np.zeros((ch, w, 3), dtype=np.float64)
        acc_weight = np.zeros((ch, w), dtype=np.float64)

        for src in donor_indices:
            if src == t:
                continue
            M_crop = chain_4dof_transform(M_step, src, t, cy0=cy0)
            warped_bgr = cv2.warpAffine(frames[src], M_crop, (w, ch), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            warped_valid = cv2.warpAffine(
                clean_donor_valid, M_crop, (w, ch), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0
            )

            # Reject heavily mismatched frames on the outer ring first
            ring_valid = outer_ring_c & (warped_valid > 0.9)
            if np.sum(ring_valid) > 60:
                diff_ring = float(np.median(np.abs(target_c[ring_valid] - warped_bgr[ring_valid])))
                if diff_ring > ring_diff_max:
                    continue

            # Smooth local illumination bias field (61x61) prevents flat grey patches across gradients
            both_valid = target_valid_c * (warped_valid > 0.85).astype(np.float32)
            bias_den = cv2.GaussianBlur(both_valid, (61, 61), 20.0) + 1e-4
            bias_num = cv2.GaussianBlur((target_c - warped_bgr) * both_valid[:, :, None], (61, 61), 20.0)
            local_bias = np.clip(bias_num / bias_den[:, :, None], -28.0, 28.0)
            warped_bgr = np.clip(warped_bgr + local_bias, 0, 255)

            abs_diff = np.mean(np.abs(target_c - warped_bgr), axis=2) * both_valid
            local_err_num = cv2.GaussianBlur(abs_diff, (k_sz, k_sz), k_sig)
            local_err_den = cv2.GaussianBlur(both_valid, (k_sz, k_sz), k_sig) + 1e-4
            local_match_w = np.exp(-(((local_err_num / local_err_den) / float(local_err_scale)) ** 2))

            valid_w = np.clip((warped_valid - 0.75) * 4.0, 0.0, 1.0) ** 2
            temporal_w = 1.0 / (1.0 + 0.12 * abs(src - t))
            w_map = valid_w * temporal_w * local_match_w
            acc_color += warped_bgr.astype(np.float64) * w_map[:, :, None]
            acc_weight += w_map

        donor_conf = np.clip(acc_weight / 0.12, 0.0, 1.0)
        donor_rgb = np.where((acc_weight > 0.02)[:, :, None], acc_color / np.maximum(acc_weight[:, :, None], 1e-4), target_c)

        lama_full = lama.inpaint_roi(frames[t], text_mask, pad_context=pad_context, feather_px=feather_px, match_grain=True)[
            cy0:cy1, :
        ].astype(np.float32)
        donor_raw = np.clip((donor_conf - 0.55) / 0.35, 0.0, 1.0).astype(np.float32)
        donor_alpha = cv2.GaussianBlur(donor_raw, (15, 15), 4.0)[:, :, None]
        prelim = donor_alpha * donor_rgb + (1.0 - donor_alpha) * lama_full

        blended_c = target_c * (1.0 - alpha_c) + prelim * alpha_c
        full_out[cy0:cy1, :] = np.clip(blended_c, 0, 255).astype(np.uint8)
        results[t] = full_out
    return results


def _build_tracked_ref_masks(
    work_frames: list[np.ndarray],
    grays: list[np.ndarray],
    rule: dict,
) -> dict[int, np.ndarray]:
    """Warp reference mask boxes across [s0..e0] using 4-DOF optical flow."""
    h, w = work_frames[0].shape[:2]
    s0 = max(0, int(rule["start_frame"]) - 1)
    e0 = min(len(work_frames) - 1, int(rule["end_frame"]) - 1)
    ref_idx = max(s0, min(e0, int(rule.get("ref_frame", rule["start_frame"])) - 1))

    mask_ref = np.zeros((h, w), dtype=np.uint8)
    for x0, y0, x1, y1 in rule["boxes"]:
        x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(w, int(x1)), min(h, int(y1))
        if rule.get("mask_mode") == "bright":
            roi = work_frames[ref_idx][y0:y1, x0:x1]
            br = (np.max(roi, axis=2) > int(rule.get("bright_thresh", 120))).astype(np.uint8) * 255
            br = dilate_ellipse(br, int(rule.get("dilate_px", 5)), int(rule.get("dilate_px", 5)))
            mask_ref[y0:y1, x0:x1] |= br
        else:
            mask_ref[y0:y1, x0:x1] = 255

    ty0, ty1 = rule.get("track_y", [int(h * 0.24), int(h * 0.72)])
    track_base = np.zeros((h, w), dtype=np.uint8)
    track_base[int(ty0) : int(ty1), int(w * 0.05) : int(w * 0.95)] = 255
    track_mask = cv2.bitwise_and(track_base, cv2.bitwise_not(mask_ref))
    m_step = compute_4dof_flow(grays, s0, e0, track_mask)

    warped_masks: dict[int, np.ndarray] = {}
    for t in range(s0, e0 + 1):
        m_mat = chain_4dof_transform(m_step, ref_idx, t, cy0=0)
        wm = cv2.warpAffine(mask_ref, m_mat, (w, h), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        warped_masks[t] = (wm > 127).astype(np.uint8) * 255
    return warped_masks


def encode_bgr_frames(frames: list[np.ndarray], out_mp4: Path, fps: float = 30.0) -> None:
    h, w = frames[0].shape[:2]
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{w}x{h}", "-pix_fmt", "bgr24", "-r", str(fps),
        "-i", "-",
        "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    for fr in frames:
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed for {out_mp4}:\n{err}")


def cmd_clean(args: argparse.Namespace) -> None:
    """Clean text overlays via zero-halo LaMa neural inpainting (`lama` / `lama_hybrid`), 4-DOF temporal reconstruction (`temporal_4dof`), or legacy `telea`.

    Rule JSON format (all frame numbers 1-based inclusive):
    [
      {"mode": "lama", "start_frame": 1, "end_frame": 58,
       "boxes": [[108,880,612,1034]], "outline_px": 6, "emoji_boxes": []},
      {"mode": "lama_hybrid", "start_frame": 46, "end_frame": 86,
       "boxes": [[132,865,588,942]], "track_y": [160,820], "outline_px": 6},
      {"mode": "tracked_erase", "start_frame": 1, "end_frame": 58, "ref_frame": 29,
       "boxes": [[95,768,278,806]], "backend": "lama"},
      {"mode": "tracked_blur", "start_frame": 1, "end_frame": 58, "ref_frame": 29,
       "boxes": [[0,200,720,278]], "blur_sigma": 16.0}
    ]
    """
    src = Path(args.input)
    out = Path(args.out)
    rules = json.loads(Path(args.config).read_text(encoding="utf-8"))

    cap = cv2.VideoCapture(str(src))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    frames: list[np.ndarray] = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frames.append(frame)
    cap.release()

    h, w = frames[0].shape[:2]
    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
    work_frames = [f.copy() for f in frames]

    # Pass 1: Neural LaMa / Hybrid / Legacy 4-DOF screen cleanup on clean unmodified source frames
    for r_i, rule in enumerate(rules, start=1):
        mode = rule.get("mode", "telea")
        if mode not in ("temporal_4dof", "lama", "lama_hybrid"):
            continue
        s0 = max(0, int(rule["start_frame"]) - 1)
        e0 = min(len(frames) - 1, int(rule["end_frame"]) - 1)
        boxes = [tuple(int(v) for v in b) for b in rule["boxes"]]
        emoji_boxes = [tuple(int(v) for v in b) for b in rule.get("emoji_boxes", [])] or None
        print(f"[clean] rule {r_i}/{len(rules)} mode={mode} frames={s0 + 1}..{e0 + 1}", flush=True)

        if mode in ("lama", "lama_hybrid"):
            text_mask = build_tight_text_mask(
                frames,
                s0,
                e0,
                boxes,
                white_thresh=int(rule.get("white_thresh", 158)),
                diff_thresh=int(rule.get("diff_thresh", 56)),
                static_std_thresh=float(rule.get("static_std_thresh", 36.0)),
                static_check=bool(rule.get("static_check", True)),
                outline_px=int(rule.get("outline_px", 9)),
                emoji_boxes=emoji_boxes,
                emoji_std_thresh=float(rule.get("emoji_std_thresh", 13.0)),
                emoji_dilate_px=int(rule.get("emoji_dilate_px", 7)),
                min_y=rule.get("min_y"),
                max_y=rule.get("max_y"),
            )
            if not np.any(text_mask):
                continue
            if mode == "lama":
                rec = clean_segment_lama(
                    frames,
                    s0,
                    e0,
                    text_mask,
                    pad_context=int(rule.get("pad_context", 64)),
                    feather_px=int(rule.get("feather_px", 2)),
                    match_grain=bool(rule.get("match_grain", True)),
                    temporal_smooth=bool(rule.get("temporal_smooth", True)),
                )
            else:
                rec = reconstruct_segment_lama_hybrid(
                    frames,
                    grays,
                    s0,
                    e0,
                    text_mask,
                    boxes,
                    track_y=tuple(rule["track_y"]) if rule.get("track_y") else None,
                    donor_margin=int(rule.get("donor_margin", 6)),
                    local_err_ksize=int(rule.get("local_err_ksize", 15)),
                    local_err_scale=float(rule.get("local_err_scale", 2.5)),
                    ring_diff_max=float(rule.get("ring_diff_max", 10.0)),
                    max_donors=int(rule.get("max_donors", 24)),
                    pad_context=int(rule.get("pad_context", 64)),
                    feather_px=int(rule.get("feather_px", 2)),
                )
            ys_m, xs_m = np.where(text_mask > 0)
            y_box_min = max(0, int(ys_m.min()) - 10)
            y_box_max = min(h, int(ys_m.max()) + 11)
            x_box_min = max(0, int(xs_m.min()) - 10)
            x_box_max = min(w, int(xs_m.max()) + 11)
            for t_idx, repaired in rec.items():
                work_frames[t_idx][y_box_min:y_box_max, x_box_min:x_box_max] = repaired[y_box_min:y_box_max, x_box_min:x_box_max]
        else:
            core = get_temporal_text_core(
                frames,
                s0,
                e0,
                boxes,
                white_thresh=int(rule.get("white_thresh", 170)),
                include_dark_stroke=bool(rule.get("include_dark_stroke", False)),
                stroke_px=int(rule.get("stroke_px", 7)),
                stroke_thresh=int(rule.get("stroke_thresh", 68)),
                emoji_boxes=emoji_boxes,
                emoji_std_thresh=float(rule.get("emoji_std_thresh", 18.0)),
            )
            force_horiz = {int(k): int(v) for k, v in rule.get("force_horiz_x_lt", {}).items()}
            rec = reconstruct_segment_temporal_4dof(
                frames,
                grays,
                s0,
                e0,
                core,
                boxes,
                track_y=tuple(rule["track_y"]) if rule.get("track_y") else None,
                target_rx=int(rule.get("target_rx", 11)),
                target_ry=int(rule.get("target_ry", 10)),
                donor_rx=int(rule.get("donor_rx", 14)),
                donor_ry=int(rule.get("donor_ry", 13)),
                min_y=rule.get("min_y"),
                max_y=rule.get("max_y"),
                force_horiz_x_lt_1based=force_horiz or None,
                fallback=str(rule.get("fallback", "horiz")),
                local_err_ksize=int(rule.get("local_err_ksize", 41)),
                local_err_scale=float(rule.get("local_err_scale", 6.5)),
                max_donors=int(rule.get("max_donors", 24)),
            )
            all_boxes = boxes + (emoji_boxes or [])
            y_box_min = max(0, min(b[1] for b in all_boxes) - 75)
            y_box_max = min(h, max(b[3] for b in all_boxes) + 75)
            for t_idx, repaired in rec.items():
                work_frames[t_idx][y_box_min:y_box_max, :] = repaired[y_box_min:y_box_max, :]

    # Pass 2: 4-DOF tracked brand/URL erase (LaMa or Telea) or privacy blur onto work_frames
    for r_i, rule in enumerate(rules, start=1):
        mode = rule.get("mode", "telea")
        if mode not in ("tracked_erase", "tracked_blur"):
            continue
        warped_masks = _build_tracked_ref_masks(work_frames, grays, rule)
        if mode == "tracked_erase":
            default_backend = "lama" if LaMaInpainter.is_available() else "telea"
            backend = str(rule.get("backend", default_backend)).lower()
            print(f"[clean] rule {r_i}/{len(rules)} mode=tracked_erase backend={backend} frames={rule['start_frame']}..{rule['end_frame']}", flush=True)
            if backend == "lama":
                lama = LaMaInpainter.get_instance()
                pad_ctx = int(rule.get("pad_context", 64))
                fpx = int(rule.get("feather_px", 2))
                for t_idx, mask_t in warped_masks.items():
                    if np.any(mask_t):
                        work_frames[t_idx] = lama.inpaint_roi(work_frames[t_idx], mask_t, pad_context=pad_ctx, feather_px=fpx, match_grain=True)
            else:
                rad = int(rule.get("radius", 6))
                sigma = float(rule.get("grain_sigma", 1.2))
                for t_idx, mask_t in warped_masks.items():
                    if np.any(mask_t):
                        work_frames[t_idx] = telea_inpaint_with_grain(work_frames[t_idx], mask_t, radius=rad, grain_sigma=sigma)
        else:
            blur_sigma = float(rule.get("blur_sigma", 14.0))
            feather_px = max(1, int(rule.get("feather_px", 8)))
            k_sz = feather_px * 2 + 1
            for t_idx, mask_t in warped_masks.items():
                if not np.any(mask_t):
                    continue
                alpha_m = cv2.GaussianBlur(mask_t.astype(np.float32) / 255.0, (k_sz, k_sz), feather_px * 0.4)[:, :, None]
                blurred = cv2.GaussianBlur(work_frames[t_idx], (0, 0), sigmaX=blur_sigma, sigmaY=blur_sigma).astype(np.float32)
                base_f = work_frames[t_idx].astype(np.float32)
                work_frames[t_idx] = np.clip(base_f * (1.0 - alpha_m) + blurred * alpha_m, 0, 255).astype(np.uint8)

    # Pass 3: Legacy Pill / Telea rules applied onto work_frames
    neural_or_tracked = ("lama", "lama_hybrid", "temporal_4dof", "tracked_erase", "tracked_blur")
    static_masks: dict[int, np.ndarray] = {}
    for r_idx, rule in enumerate(rules):
        mode = rule.get("mode", "telea")
        if mode in neural_or_tracked:
            continue
        if mode == "pill_telea":
            m = np.zeros((h, w), dtype=np.uint8)
            for rect in rule["rects"]:
                m |= rounded_rect_mask((h, w), tuple(int(v) for v in rect), radius=int(rule.get("corner_radius", 18)))
            static_masks[r_idx] = m
        elif rule.get("static_mask", True):
            ref_idx = max(0, min(len(frames) - 1, int(rule.get("ref_frame", rule["start_frame"])) - 1))
            m = np.zeros((h, w), dtype=np.uint8)
            for box in rule["boxes"]:
                m |= build_letter_silhouette_mask(
                    frames[ref_idx],
                    tuple(box),
                    white_thresh=int(rule.get("white_thresh", 165)),
                    diff_thresh=int(rule.get("diff_thresh", 60)),
                    emoji_x_min=rule.get("emoji_x_min"),
                    emoji_mode=rule.get("emoji_mode", "none"),
                    dilate_px=int(rule.get("dilate_px", 7)),
                    max_y=rule.get("max_y"),
                    extra_circle=tuple(rule["extra_circle"]) if rule.get("extra_circle") else None,
                )
            static_masks[r_idx] = m

    for idx0 in range(len(work_frames)):
        f1 = idx0 + 1
        m_telea = np.zeros((h, w), dtype=np.uint8)
        rad = 5
        for r_idx, rule in enumerate(rules):
            if rule.get("mode", "telea") in neural_or_tracked:
                continue
            if int(rule["start_frame"]) <= f1 <= int(rule["end_frame"]):
                rad = max(rad, int(rule.get("radius", 5)))
                if r_idx in static_masks:
                    m_telea |= static_masks[r_idx]
                else:
                    for box in rule["boxes"]:
                        m_telea |= build_letter_silhouette_mask(
                            work_frames[idx0],
                            tuple(box),
                            white_thresh=int(rule.get("white_thresh", 185)),
                            diff_thresh=int(rule.get("diff_thresh", 55)),
                            emoji_x_min=rule.get("emoji_x_min"),
                            emoji_mode=rule.get("emoji_mode", "none"),
                            dilate_px=int(rule.get("dilate_px", 6)),
                            max_y=rule.get("max_y"),
                            extra_circle=tuple(rule["extra_circle"]) if rule.get("extra_circle") else None,
                        )
        if np.any(m_telea):
            work_frames[idx0] = telea_inpaint_with_grain(work_frames[idx0], m_telea, radius=rad)

    encode_bgr_frames(work_frames, out, fps=fps)
    print(f"Cleaned silent video saved to {out}")


def load_emoji_sprite(name: str | None) -> Image.Image | None:
    """Load a bundled PNG emoji sprite from resources/ by key or filename."""
    if not name:
        return None
    mapping = {
        "crying": RESOURCES_DIR / "emoji_crying_pair.png",
        "skulls": RESOURCES_DIR / "emoji_skull_pair.png",
        "stars_trio": RESOURCES_DIR / "emoji_stars_trio.png",
        "persevere": RESOURCES_DIR / "emoji_persevere.png",
        "flushed": RESOURCES_DIR / "emoji_flushed.png",
        "mindblown": RESOURCES_DIR / "emoji_mindblown.png",
        "sob": RESOURCES_DIR / "emoji_sob.png",
        "thinking": RESOURCES_DIR / "emoji_thinking.png",
        "cold_sweat": RESOURCES_DIR / "emoji_cold_sweat.png",
        "blush": RESOURCES_DIR / "emoji_blush.png",
        "link": RESOURCES_DIR / "emoji_link.png",
        "key": RESOURCES_DIR / "emoji_key.png",
        "flushed_mindblown": RESOURCES_DIR / "emoji_flushed_mindblown.png",
        "sob_thinking": RESOURCES_DIR / "emoji_sob_thinking.png",
        "sweat_sob": RESOURCES_DIR / "emoji_sweat_sob.png",
        "blush_link": RESOURCES_DIR / "emoji_blush_link.png",
    }
    p = mapping.get(name, Path(name))
    return Image.open(p).convert("RGBA") if p.exists() else None


def resolve_font(font_choice: str | None, size: int) -> ImageFont.FreeTypeFont:
    path = ARIAL_BOLD if font_choice == "arialbd" and ARIAL_BOLD and Path(ARIAL_BOLD).is_file() else DEFAULT_FONT
    if path and Path(path).is_file():
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def render_top_pill_overlay(pill_cfg: dict, canvas_size: tuple[int, int] = (720, 1280)) -> Image.Image:
    """Render stepped two-row black rounded pill ('Genio: ⭐⭐⭐ / <line2>') at 2x supersampling."""
    scale = 2
    cw, ch = canvas_size
    layer = Image.new("RGBA", (cw * scale, ch * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    r1 = tuple(v * scale for v in pill_cfg.get("r1", [146, 132, 577, 208]))
    r2 = tuple(v * scale for v in pill_cfg.get("r2", [40, 202, 679, 291]))
    draw.rounded_rectangle(r1, radius=42, fill=(0, 0, 0, 255))
    draw.rounded_rectangle(r2, radius=44, fill=(0, 0, 0, 255))
    draw.rectangle((r1[0] + 36, r1[3] - 18, r1[2] - 36, r2[1] + 18), fill=(0, 0, 0, 255))

    font_name = pill_cfg.get("font", "arialbd")
    f_r1 = resolve_font(font_name, 88)
    label1 = pill_cfg["line1"]
    b1 = draw.textbbox((0, 0), label1, font=f_r1)
    lw1, lh1 = b1[2] - b1[0], b1[3] - b1[1]

    emoji1 = load_emoji_sprite(pill_cfg.get("emoji1"))
    if emoji1 is not None:
        target_h = 92
        target_w = int(round(emoji1.width * (target_h / max(1, emoji1.height))))
        emo_2x = emoji1.resize((target_w, target_h), Image.Resampling.LANCZOS)
        gap = 18
        total_w1 = lw1 + gap + target_w
        sx1 = (r1[0] + r1[2]) // 2 - total_w1 // 2
        cy1 = (r1[1] + r1[3]) // 2
        draw.text((sx1 - b1[0], cy1 - lh1 // 2 - b1[1]), label1, font=f_r1, fill=(255, 255, 255, 255))
        layer.alpha_composite(emo_2x, (sx1 + lw1 + gap, cy1 - target_h // 2 - 2))
    else:
        cy1 = (r1[1] + r1[3]) // 2
        draw.text(((r1[0] + r1[2]) // 2 - lw1 // 2 - b1[0], cy1 - lh1 // 2 - b1[1]), label1, font=f_r1, fill=(255, 255, 255, 255))

    line2 = pill_cfg["line2"]
    f_r2 = resolve_font(font_name, 88)
    b2 = draw.textbbox((0, 0), line2, font=f_r2)
    max_w2 = (r2[2] - r2[0]) - 64
    if (b2[2] - b2[0]) > max_w2:
        f_r2 = resolve_font(font_name, int(88 * max_w2 / (b2[2] - b2[0])))
        b2 = draw.textbbox((0, 0), line2, font=f_r2)
    lw2, lh2 = b2[2] - b2[0], b2[3] - b2[1]
    draw.text(((r2[0] + r2[2]) // 2 - lw2 // 2 - b2[0], (r2[1] + r2[3]) // 2 - lh2 // 2 - b2[1]), line2, font=f_r2, fill=(255, 255, 255, 255))

    return layer.resize(canvas_size, Image.Resampling.LANCZOS)


def render_tiktok_overlay(
    lines: list[dict],
    y_start: int | None = None,
    cy_center: int | None = None,
    font_size: int = 36,
    line_gap: int = 6,
    stroke_w: int = 4,
    font_choice: str | None = None,
    canvas_size: tuple[int, int] = (720, 1280),
) -> Image.Image:
    """Render supersampled 2x TikTok-style bold white text with black border + optional emoji & suffix."""
    scale = 2
    cw, ch = canvas_size
    layer = Image.new("RGBA", (cw * scale, ch * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    max_w_2x = cw * scale - 48

    def _measure_block(f_sz: int, s_w: int) -> tuple[ImageFont.FreeTypeFont, int, list[tuple]]:
        f = resolve_font(font_choice, f_sz * scale)
        sw_px = s_w * scale
        items_out = []
        for item in lines:
            text = item["text"]
            suffix = item.get("suffix", "")
            bbox = draw.textbbox((0, 0), text, font=f, stroke_width=sw_px)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            emoji_sprite = load_emoji_sprite(item.get("emoji"))
            ew, eh, scaled_emoji = 0, 0, None
            if emoji_sprite is not None:
                target_h = int(f_sz * scale * 1.04)
                ratio = target_h / max(1, emoji_sprite.height)
                ew = int(emoji_sprite.width * ratio)
                eh = target_h
                scaled_emoji = emoji_sprite.resize((ew, eh), Image.Resampling.LANCZOS)
            b_suf = draw.textbbox((0, 0), suffix, font=f, stroke_width=sw_px) if suffix else None
            sw_suf = (b_suf[2] - b_suf[0]) if b_suf else 0
            sh_suf = (b_suf[3] - b_suf[1]) if b_suf else 0
            gap_pre = int(item.get("emoji_gap_2x", -6 if suffix else 8 * scale)) if scaled_emoji is not None else 0
            gap_post = int(item.get("suffix_gap_2x", -6)) if (scaled_emoji is not None and suffix) else 0
            total_w = tw + gap_pre + ew + gap_post + sw_suf
            items_out.append((item, bbox, tw, th, suffix, b_suf, sh_suf, scaled_emoji, ew, eh, gap_pre, gap_post, total_w))
        return f, sw_px, items_out

    font, sw, measured = _measure_block(font_size, stroke_w)
    widest = max((m[12] for m in measured), default=0)
    if widest > max_w_2x and widest > 0:
        shrink = max_w_2x / float(widest)
        new_fs = max(16, int(font_size * shrink))
        new_sw = max(2, int(round(stroke_w * shrink)))
        font, sw, measured = _measure_block(new_fs, new_sw)

    total_h = sum(m[3] for m in measured) + line_gap * scale * max(0, len(measured) - 1)
    cy = (cy_center * scale - total_h // 2) if cy_center is not None else (y_start or 310) * scale

    for item, bbox, tw, th, suffix, b_suf, sh_suf, scaled_emoji, ew, eh, gap_pre, gap_post, total_w in measured:
        sx = (cw * scale - total_w) // 2
        draw.text(
            (sx - bbox[0], cy - bbox[1]),
            item["text"],
            font=font,
            fill=(255, 255, 255, 255),
            stroke_width=sw,
            stroke_fill=(0, 0, 0, 255),
        )
        if scaled_emoji is not None:
            ex = sx + tw + gap_pre
            ey = cy + (th - eh) // 2
            layer.alpha_composite(scaled_emoji, (ex, ey))
            if suffix and b_suf is not None:
                sx2 = ex + ew + gap_post
                draw.text(
                    (sx2 - b_suf[0], cy + (th - sh_suf) // 2 - b_suf[1]),
                    suffix,
                    font=font,
                    fill=(255, 255, 255, 255),
                    stroke_width=sw,
                    stroke_fill=(0, 0, 0, 255),
                )
        cy += th + line_gap * scale

    return layer.resize(canvas_size, Image.Resampling.LANCZOS)


def cmd_caption(args: argparse.Namespace) -> None:
    """Apply TikTok-style Italian captions & stepped black pills from JSON onto a video, normalized 720x1280 30fps (`-an`)."""
    src = Path(args.input)
    out = Path(args.out)
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    w, h = cfg.get("target_size", [720, 1280])

    cards = []
    for c in cfg["cards"]:
        if "pill" in c:
            ov = render_top_pill_overlay(c["pill"], canvas_size=(w, h))
        else:
            ov = render_tiktok_overlay(
                c["lines"],
                y_start=c.get("y_start"),
                cy_center=c.get("cy_center"),
                font_size=int(c.get("font_size", 36)),
                line_gap=int(c.get("line_gap", 6)),
                stroke_w=int(c.get("stroke_w", 4)),
                font_choice=c.get("font"),
                canvas_size=(w, h),
            )
        cards.append((int(c["start_frame"]), int(c["end_frame"]), ov))

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        raw_frames = tmp_path / "raw"
        out_frames = tmp_path / "out"
        raw_frames.mkdir()
        out_frames.mkdir()

        vf = f"scale={w}:{h}:flags=lanczos:force_original_aspect_ratio=increase,crop={w}:{h},fps=30"
        subprocess.run(["ffmpeg", "-y", "-i", str(src), "-vf", vf, str(raw_frames / "frame_%04d.bmp")], check=True, stderr=subprocess.DEVNULL)
        for idx, fpath in enumerate(sorted(raw_frames.glob("frame_*.bmp")), start=1):
            im = Image.open(fpath).convert("RGBA")
            for s_f, e_f, ov in cards:
                if s_f <= idx <= e_f:
                    im = Image.alpha_composite(im, ov)
            im.convert("RGB").save(out_frames / fpath.name)

        subprocess.run(
            [
                "ffmpeg", "-y",
                "-framerate", "30",
                "-i", str(out_frames / "frame_%04d.bmp"),
                "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-an",
                str(out),
            ],
            check=True,
            stderr=subprocess.DEVNULL,
        )
    print(f"Captioned silent clip saved to {out}")


def _detect_rms_beat_drop(aud_path: Path) -> float | None:
    """Detect sharpest 50ms RMS energy surge after t=0.8s (likely mashup drop or beat impact)."""
    try:
        raw = subprocess.check_output(
            ["ffmpeg", "-y", "-i", str(aud_path), "-vn", "-ac", "1", "-ar", "22050", "-f", "s16le", "-"],
            stderr=subprocess.DEVNULL,
        )
        pcm = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
        if pcm.size < 22050:
            return None
        hop = 1102  # 50 ms
        n_frames = pcm.size // hop
        frames_pcm = pcm[: n_frames * hop].reshape(n_frames, hop)
        rms = np.sqrt(np.mean(frames_pcm ** 2, axis=1) + 1e-6)
        start_i = int(0.8 / 0.05)
        end_i = min(n_frames - 1, int(9.0 / 0.05))
        if end_i <= start_i + 2:
            return None
        best_i = None
        best_score = -1.0
        for i in range(start_i, end_i):
            prev_mean = float(np.mean(rms[max(0, i - 6) : i])) + 1e-3
            next_mean = float(np.mean(rms[i : min(n_frames, i + 6)]))
            ratio = next_mean / prev_mean
            jump = (next_mean - prev_mean) * ratio
            if jump > best_score:
                best_score = jump
                best_i = i
        return round(best_i * 0.05, 2) if best_i is not None else None
    except Exception:
        return None


def cmd_find_audio(args: argparse.Namespace) -> None:
    """Identify exact song/mashup/remix, RMS beat-drop timing, and TikTok Sound search queries via multi-window Shazam + listening checklist."""
    import warnings
    warnings.filterwarnings("ignore")
    hook = getattr(args, "hook", None)
    drop_hint = float(getattr(args, "drop_hint", 3.8))
    tempo_sweep = bool(getattr(args, "tempo_sweep", False))

    print("=" * 72)
    print("PROTOCOLLO AUDIO MUTE-FIRST & RICERCA SUONI TIKTOK (MULTI-WINDOW)")
    print("=" * 72)
    print("\n[FASE 1 OBBLIGATORIA - ASCOLTO DIRETTO CON read_file]")
    print("  Shazam singolo puo fallire sui mashup o scambiare vocalizzi epici per cover errate")
    print("  (es. 'Defying Gravity' di Cynthia Erivo scambiato per 'Just Breathe').")
    print("  -> Apri SEMPRE l'audio con `read_file` e trascrivi parole pre-drop e post-drop.")

    # Metodo 1: Ricerca Diretta Suoni con Testo del Meme / Mashup
    print("\n[METODO 1 - RICERCA DIRETTA SCHEDA 'SUONI' SU TIKTOK (CONSIGLIATO)]")
    print("  1. Esporta e carica SOLO il video `*-TIKTOK-MUTO.mp4` (`-an`).")
    print("  2. Apri TikTok -> Aggiungi suono -> scheda 'Suoni' (NON 'Top' o 'Video').")
    if hook:
        print(f"  3. Cerca esattamente: \"{hook}\"")
        variants = []
        if "3" in hook:
            variants.append(hook.replace("3", "tre"))
        elif "tre" in hook.lower():
            variants.append(hook.lower().replace("tre", "3"))
        for v in variants:
            print(f"     oppure: \"{v}\"")
    else:
        print("  3. Cerca 'Song A x Song B' + eventuale creator (es. 'Rock That Body x Outside' o 'Defying Gravity x God Is chris7ianrose').")
    print("  4. Nel mixer TikTok imposta: Suono originale = 0% | Suono aggiunto = 100%.")
    print("  ⚠️  NOTA ACCOUNT: i mashup commerciali virali richiedono un account Personale / Creator")
    print("     (gli account Business vedono solo la Commercial Music Library / CML).")

    # Metodo 2: Multi-Window Shazam + Beat Drop + Tempo Sweep
    print("\n[METODO 2 - MULTI-WINDOW SHAZAM + RMS BEAT-DROP + TEMPO SWEEP]")
    aud_path = Path(args.audio)
    if not aud_path.exists():
        print(f"File audio non trovato: {aud_path}")
        print("=" * 72)
        return

    meta = probe_video(aud_path)
    dur = float(meta.get("format", {}).get("duration", 15.0))
    rms_drop = _detect_rms_beat_drop(aud_path)
    if rms_drop is not None:
        print(f"  RMS Peak Surge / Beat Drop stimato: +{rms_drop:.2f}s (drop_hint usato={drop_hint:.2f}s)")

    import asyncio
    try:
        from shazamio import Shazam
    except ImportError:
        print("NOTA: 'shazamio' non installato (`pip install shazamio`).")
        print("=" * 72)
        return

    async def _recognize_window(sh: Shazam, seg_mp3: Path) -> dict | None:
        try:
            return await asyncio.wait_for(sh.recognize(str(seg_mp3)), timeout=15.0)
        except Exception as exc:
            print(f"    (timeout/err finestra {seg_mp3.name}: {exc})")
            return None

    async def _run_sweep() -> dict[str, tuple[str, str, float | None, str | None]]:
        sh = Shazam()
        found: dict[str, tuple[str, str, float | None, str | None]] = {}
        pre_dur = max(2.2, min(drop_hint, dur))
        post_start = min(max(0.0, drop_hint), max(0.0, dur - 2.2))
        post_dur = max(2.2, min(14.0, dur - post_start))
        windows = [
            ("full", 0.0, min(15.0, dur), 1.0),
            ("pre", 0.0, pre_dur, 1.0),
            ("post", post_start, post_dur, 1.0),
        ]
        with tempfile.TemporaryDirectory() as td:
            for idx_w, (w_name, ss, wd, rate) in enumerate(windows):
                seg = Path(td) / f"{w_name}_{rate:.2f}.mp3"
                subprocess.run(
                    ["ffmpeg", "-y", "-ss", f"{ss:.3f}", "-t", f"{wd:.3f}", "-i", str(aud_path), "-c:a", "libmp3lame", "-q:a", "2", str(seg)],
                    stderr=subprocess.DEVNULL,
                )
                if idx_w > 0:
                    await asyncio.sleep(0.8)
                res = await _recognize_window(sh, seg)
                tr = (res or {}).get("track")
                ms = (res or {}).get("matches", [])
                if tr:
                    off = float(ms[0]["offset"]) if ms and "offset" in ms[0] else None
                    found[w_name] = (str(tr.get("title", "")), str(tr.get("subtitle", "")), off, tr.get("url"))

            if not found and tempo_sweep:
                for rate in (0.82, 1.20):
                    seg = Path(td) / f"sweep_{rate:.2f}.mp3"
                    subprocess.run(
                        [
                            "ffmpeg", "-y", "-i", str(aud_path), "-t", "15",
                            "-af", f"asetrate=48000*{rate:.4f},aresample=48000",
                            "-c:a", "libmp3lame", "-q:a", "2", str(seg),
                        ],
                        stderr=subprocess.DEVNULL,
                    )
                    await asyncio.sleep(0.8)
                    res = await _recognize_window(sh, seg)
                    tr = (res or {}).get("track")
                    ms = (res or {}).get("matches", [])
                    if tr:
                        off = float(ms[0]["offset"]) if ms and "offset" in ms[0] else None
                        found[f"tempo_{rate:.2f}x"] = (str(tr.get("title", "")), str(tr.get("subtitle", "")), off, tr.get("url"))
        return found

    try:
        matches_by_win = asyncio.run(_run_sweep())
        if not matches_by_win:
            print("  Nessun match automatico. Verifica con ascolto diretto + demucs/UVR o test manuale:")
            print("    ffmpeg -i audio.mp3 -af \"asetrate=48000*1.23,aresample=48000\" audio_fast.mp3")
        else:
            for w_name, (title, artist, off, url) in matches_by_win.items():
                off_str = f"{int(off // 60):02d}:{off % 60:05.2f} ({off:.2f}s)" if off is not None else "n/a"
                print(f"  [{w_name}] {title} — {artist} | Forbici={off_str} | {url or ''}")
            if "pre" in matches_by_win and "post" in matches_by_win:
                t_pre, a_pre = matches_by_win["pre"][:2]
                t_post, a_post = matches_by_win["post"][:2]
                if t_pre.lower() != t_post.lower():
                    print(f"\n  >>> MASHUP / TRANSITION DETECTED: {t_pre} ({a_pre})  x  {t_post} ({a_post}) <<<")
                    print(f"  >>> Query TikTok consigliata (Suoni): \"{t_pre} x {t_post}\"")
    except Exception as exc:
        print(f"Errore durante analisi multi-finestra: {exc}")
    print("=" * 72)


def _resolve_template_dir(template_arg: str) -> Path:
    """Resolve template directory from explicit path or short ID (e.g. 'rock-v1') under 17-hook-swap-factory/templates."""
    p = Path(template_arg)
    if (p / "template.json").is_file():
        return p.resolve()
    candidates = [
        Path.cwd() / "freebuff-export" / "17-hook-swap-factory" / "templates" / template_arg,
        SKILL_DIR.parents[2] / "freebuff-export" / "17-hook-swap-factory" / "templates" / template_arg,
    ]
    for cand in candidates:
        if (cand / "template.json").is_file():
            return cand.resolve()
    raise FileNotFoundError(f"Template '{template_arg}' not found (looked for template.json in {p} and workspace templates/).")


def _fit_and_caption_face_clip(
    src_mp4: Path,
    target_frames: int,
    out_mp4: Path,
    card_cfg: dict | None,
    *,
    size: tuple[int, int] = (720, 1280),
    fps: int = 30,
    start_s: float = 0.0,
    fit_mode: str = "smart",
) -> None:
    """Normalize face clip to 720x1280 @ 30fps, match exact target_frames without looping, and burn caption card."""
    w, h = size
    meta = probe_video(src_mp4)
    src_dur = float(meta["format"]["duration"])
    target_dur = target_frames / float(fps)
    avail_dur = max(0.1, src_dur - start_s)
    ratio = avail_dur / target_dur

    with tempfile.TemporaryDirectory() as tmp:
        norm_mp4 = Path(tmp) / "norm.mp4"
        vf_parts = []
        if start_s > 0.001:
            vf_parts.append(f"trim=start={start_s:.4f},setpts=PTS-STARTPTS")
        if fit_mode == "speed" or (fit_mode == "smart" and 0.78 <= ratio <= 1.35):
            vf_parts.append(f"setpts=(PTS-STARTPTS)/{ratio:.6f}")
        vf_parts.append(f"scale={w}:{h}:flags=lanczos:force_original_aspect_ratio=increase,crop={w}:{h},fps={fps}")
        vf = ",".join(vf_parts)

        cmd = ["ffmpeg", "-y", "-i", str(src_mp4), "-vf", vf]
        if not (fit_mode == "speed" or (fit_mode == "smart" and 0.78 <= ratio <= 1.35)) and avail_dur >= target_dur:
            cmd.extend(["-t", f"{target_dur + 0.08:.4f}"])
        cmd.extend(["-an", "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", str(norm_mp4)])
        subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)

        cap = cv2.VideoCapture(str(norm_mp4))
        frames: list[np.ndarray] = []
        while len(frames) < target_frames:
            ok, fr = cap.read()
            if not ok or fr is None:
                break
            frames.append(fr)
        cap.release()
        if not frames:
            raise RuntimeError(f"Could not read frames from {src_mp4}")
        while len(frames) < target_frames:
            frames.append(frames[-1].copy())
        frames = frames[:target_frames]

        if card_cfg:
            ov = render_tiktok_overlay(
                card_cfg["lines"],
                y_start=card_cfg.get("y_start"),
                cy_center=card_cfg.get("cy_center"),
                font_size=int(card_cfg.get("font_size", 36)),
                line_gap=int(card_cfg.get("line_gap", 6)),
                stroke_w=int(card_cfg.get("stroke_w", 4)),
                font_choice=card_cfg.get("font"),
                canvas_size=(w, h),
            )
            ov_np = np.array(ov)
            alpha = ov_np[:, :, 3:4].astype(np.float32) / 255.0
            rgb_over = ov_np[:, :, :3][:, :, ::-1].astype(np.float32)
            sf = int(card_cfg.get("start_frame", 1))
            ef = int(card_cfg.get("end_frame", target_frames))
            for idx in range(target_frames):
                f1 = idx + 1
                if sf <= f1 <= ef:
                    base_f = frames[idx].astype(np.float32)
                    frames[idx] = np.clip(base_f * (1.0 - alpha) + rgb_over * alpha, 0, 255).astype(np.uint8)

        encode_bgr_frames(frames, out_mp4, fps=float(fps))


def _mux_exact_audio(out_mute: Path, audio_mp3: Path, out_audio: Path) -> None:
    """Mux audio onto mute MP4 preserving 100% of video frames (never uses -shortest truncation)."""
    v_meta = probe_video(out_mute)
    v_dur = float(v_meta["format"]["duration"])
    a_meta = probe_video(audio_mp3)
    a_dur = float(a_meta["format"]["duration"])
    af = f"apad,atrim=0:{v_dur:.6f}" if a_dur < v_dur else f"atrim=0:{v_dur:.6f}"
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(out_mute),
            "-i", str(audio_mp3),
            "-map", "0:v", "-map", "1:a",
            "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            str(out_audio),
        ],
        check=True,
        stderr=subprocess.DEVNULL,
    )


def _concat_parts(parts: list[Path], out_mute: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        concat_txt = Path(tmp) / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in parts) + "\n", encoding="utf-8")
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an",
                str(out_mute),
            ],
            check=True,
            stderr=subprocess.DEVNULL,
        )


def cmd_assemble(args: argparse.Namespace) -> None:
    """Concatenate captioned clips into final silent MP4 (and optional audio-muxed MP4 preserving all video frames)."""
    parts = [Path(p).resolve() for p in args.parts]
    out_mute = Path(args.out).resolve()
    _concat_parts(parts, out_mute)
    print(f"Final silent reel saved to {out_mute}")

    if args.audio and args.out_audio:
        out_audio = Path(args.out_audio).resolve()
        _mux_exact_audio(out_mute, Path(args.audio).resolve(), out_audio)
        print(f"Final reel with audio saved to {out_audio}")


def cmd_swap_hook(args: argparse.Namespace) -> None:
    """Swap new intro (and optional outro) face clip(s) onto a pre-cleaned Italian PC B-roll template."""
    tpl_dir = _resolve_template_dir(args.template)
    tpl = json.loads((tpl_dir / "template.json").read_text(encoding="utf-8"))

    has_outro = bool(tpl.get("has_outro", False))
    if has_outro and not args.outro:
        raise ValueError(f"Template '{tpl.get('id', tpl_dir.name)}' requires --outro (<{tpl['outro_frames']} frames).")

    intro_src = Path(args.intro).expanduser().resolve()
    if not intro_src.is_file():
        raise FileNotFoundError(f"Intro video not found: {intro_src}")
    outro_src = Path(args.outro).expanduser().resolve() if args.outro else None
    if outro_src and not outro_src.is_file():
        raise FileNotFoundError(f"Outro video not found: {outro_src}")

    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    w, h = tpl.get("size", [720, 1280])
    fps = int(tpl.get("fps", 30))

    # Build hook caption config (with optional overrides)
    hook_card = json.loads(json.dumps(tpl["default_hook_card"]))
    if args.hook_text:
        parts_txt = [p.strip() for p in args.hook_text.split("|") if p.strip()]
        hook_card["lines"] = [{"text": line} for line in parts_txt]
    if args.hook_emoji and hook_card["lines"]:
        hook_card["lines"][-1]["emoji"] = args.hook_emoji
    if args.hook_cy is not None:
        hook_card["cy_center"] = int(args.hook_cy)

    audio_mp3 = (tpl_dir / tpl["audio_mp3"]).resolve()
    platforms = ["ig", "tiktok"] if args.platform == "both" else [args.platform]

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        intro_cap = tmp_dir / "intro_captioned.mp4"
        _fit_and_caption_face_clip(
            intro_src,
            int(tpl["intro_frames"]),
            intro_cap,
            hook_card,
            size=(w, h),
            fps=fps,
            start_s=float(args.intro_start),
            fit_mode=args.fit_mode,
        )

        for plat in platforms:
            tag = "IG" if plat == "ig" else "TIKTOK"
            pc_key = "pc_broll_ig" if plat == "ig" else "pc_broll_tiktok"
            pc_path = (tpl_dir / tpl[pc_key]).resolve()
            clip_parts = [intro_cap, pc_path]

            if has_outro and outro_src is not None:
                outro_key = "default_outro_card_ig" if plat == "ig" else "default_outro_card_tiktok"
                outro_card = json.loads(json.dumps(tpl[outro_key]))
                outro_cap = tmp_dir / f"outro_{plat}.mp4"
                _fit_and_caption_face_clip(
                    outro_src,
                    int(tpl["outro_frames"]),
                    outro_cap,
                    outro_card,
                    size=(w, h),
                    fps=fps,
                    start_s=float(args.outro_start),
                    fit_mode=args.fit_mode,
                )
                clip_parts.append(outro_cap)

            want_audio = bool(getattr(args, "with_audio", False)) and not bool(getattr(args, "mute_only", False))
            out_mute = out_dir / f"{args.slug}-{tag}-MUTO.mp4"
            _concat_parts(clip_parts, out_mute)
            outputs_to_check = [out_mute]
            if want_audio:
                out_audio = out_dir / f"{args.slug}-{tag}-CON-AUDIO.mp4"
                _mux_exact_audio(out_mute, audio_mp3, out_audio)
                outputs_to_check.append(out_audio)

            for p_out in outputs_to_check:
                meta = probe_video(p_out)
                vs = next(s for s in meta["streams"] if s["codec_type"] == "video")
                has_a = any(s["codec_type"] == "audio" for s in meta["streams"])
                print(
                    f"[{tag}] {p_out.name}: {vs['width']}x{vs['height']} @ {vs['r_frame_rate']} "
                    f"frames={vs.get('nb_frames')} dur={float(meta['format']['duration']):.3f}s audio={has_a}"
                )

    guide = tpl.get("audio_guide", {})
    if guide:
        print("-" * 70)
        print(f"AUDIO GUIDE ({tpl.get('id', tpl_dir.name)}):")
        if guide.get("sound_name"):
            print(f"  Suono TikTok Esatto: {guide.get('sound_name')}")
        print(f"  Metodo 1 (Ricerca Suoni IG/TikTok): {guide.get('method1_queries')}")
        print(f"  Metodo 2 (Brano Ufficiale): {guide.get('official_title')}")
        if guide.get("recognize_cue"):
            print(f"  Cue Riconoscimento & Drop: {guide.get('recognize_cue')}")
        if guide.get("scissors_offset"):
            print(f"  Forbici / Sync: {guide.get('scissors_offset')}")
        if guide.get("account_note"):
            print(f"  Account Note: {guide.get('account_note')}")
        print("-" * 70)


def main() -> None:
    parser = argparse.ArgumentParser(description="Reel Avatar Cloner pipeline helper.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_an = sub.add_parser("analyze", help="Detect scene cuts, frame diffs, keyframes and audio.")
    p_an.add_argument("video")
    p_an.add_argument("--workdir", required=True)
    p_an.add_argument("--threshold", type=float, default=0.25)
    p_an.set_defaults(func=cmd_analyze)

    p_sp = sub.add_parser("split", help="Split video into mute frame-accurate segments.")
    p_sp.add_argument("video")
    p_sp.add_argument("--cuts", required=True, help='Comma-separated "start:end" pairs, e.g. "0:6.0,6.0:end"')
    p_sp.add_argument("--workdir", required=True)
    p_sp.add_argument("--scale", default=None, help='Optional target size e.g. "720x1280" at 30fps')
    p_sp.set_defaults(func=cmd_split)

    p_cl = sub.add_parser("clean", help="Remove text overlays cleanly via neural LaMa FP32 (lama / lama_hybrid), 4-DOF temporal reconstruction, or Telea.")
    p_cl.add_argument("input")
    p_cl.add_argument("--out", required=True)
    p_cl.add_argument("--config", required=True, help="JSON rules file")
    p_cl.set_defaults(func=cmd_clean)

    p_ca = sub.add_parser("caption", help="Render TikTok-style Italian captions & pills normalized 720x1280 30fps.")
    p_ca.add_argument("input")
    p_ca.add_argument("--out", required=True)
    p_ca.add_argument("--config", required=True, help="JSON cards file")
    p_ca.set_defaults(func=cmd_caption)

    p_as = sub.add_parser("assemble", help="Concatenate final clips into mute (+ optional audio) reel.")
    p_as.add_argument("--parts", nargs="+", required=True)
    p_as.add_argument("--out", required=True)
    p_as.add_argument("--audio", default=None)
    p_as.add_argument("--out-audio", default=None)
    p_as.set_defaults(func=cmd_assemble)

    p_au = sub.add_parser("find-audio", help="Identify exact track/mashup, RMS beat-drop timing, and TikTok Sound search queries.")
    p_au.add_argument("audio")
    p_au.add_argument("--hook", type=str, default=None, help="Spoken hook / meme text to generate direct sound search queries (e.g. 'genio tre desideri')")
    p_au.add_argument("--drop-hint", type=float, default=3.8, help="Approximate beat-drop timestamp in seconds for pre/post mashup split")
    p_au.add_argument("--tempo-sweep", action="store_true", help="Retry at 0.82x and 1.20x speed if 1.0x Shazam finds no match")
    p_au.set_defaults(func=cmd_find_audio)

    p_sw = sub.add_parser("swap-hook", help="Swap new intro/outro face clip(s) onto a cleaned Italian PC B-roll template (mute-first by default).")
    p_sw.add_argument("--template", required=True, help="Template ID (rock-v1, rock-v2, gospel-v3, gospel-v4) or path")
    p_sw.add_argument("--intro", required=True, help="New intro reaction MP4")
    p_sw.add_argument("--outro", default=None, help="New outro face MP4 (required if template has_outro=true)")
    p_sw.add_argument("--hook-text", default=None, help='Override hook lines separated by "|", e.g. "ADDIO|CLAUDE MAX"')
    p_sw.add_argument("--hook-emoji", default=None, help="Override emoji key on final hook line")
    p_sw.add_argument("--hook-cy", type=int, default=None, help="Override hook vertical center Y")
    p_sw.add_argument("--platform", choices=["both", "ig", "tiktok"], default="both")
    p_sw.add_argument("--with-audio", action="store_true", help="Also export audio-muxed *-CON-AUDIO.mp4 reference video")
    p_sw.add_argument("--mute-only", action="store_true", help="Default behavior: export mute *-MUTO.mp4 only")
    p_sw.add_argument("--fit-mode", choices=["smart", "speed", "trim"], default="smart")
    p_sw.add_argument("--intro-start", type=float, default=0.0, help="Start offset seconds into --intro")
    p_sw.add_argument("--outro-start", type=float, default=0.0, help="Start offset seconds into --outro")
    p_sw.add_argument("--slug", required=True, help="Output file slug prefix")
    p_sw.add_argument("--out-dir", required=True, help="Output directory")
    p_sw.set_defaults(func=cmd_swap_hook)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
