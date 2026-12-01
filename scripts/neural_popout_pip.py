"""Neural human portrait 3D pop-out PIP builder (rembg u2net_human_seg -> VP9 yuva420p WebM).
Keeps full chin, neck, shoulders & podcast mic inside the rounded studio card while cleanly popping
the top of the head & wispy hair bun in 3D ABOVE the rounded top border with ZERO background leak.
"""
import argparse
import pathlib
import subprocess
import sys
import cv2
import numpy as np
from PIL import Image
from rembg import new_session, remove


def make_rounded_card_mask(w: int, h: int, card_top: int, radius: int) -> np.ndarray:
    mask = np.zeros((h, w), dtype=np.uint8)
    # Full rectangle below the top corner radius
    mask[card_top + radius :, :] = 255
    # Center strip between top corners
    mask[card_top : card_top + radius, radius : w - radius] = 255
    # Top-left and top-right rounded corners
    cv2.circle(mask, (radius, card_top + radius), radius, 255, -1, lineType=cv2.LINE_AA)
    cv2.circle(mask, (w - radius - 1, card_top + radius), radius, 255, -1, lineType=cv2.LINE_AA)
    return mask


def process_clip(
    inp: pathlib.Path,
    out_webm: pathlib.Path,
    session,
    out_w: int = 948,
    out_h: int = 900,
    card_top: int = 136,
    radius: int = 48,
    crop_y_frac: float = 0.08,
    preview_png: pathlib.Path | None = None,
) -> None:
    cap = cv2.VideoCapture(str(inp))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    # Scale source width to out_w so aspect ratio stays 100% undistorted
    scaled_h = int(round(src_h * (out_w / src_w)))
    y0 = max(0, min(scaled_h - out_h, int(round(scaled_h * crop_y_frac))))
    card_mask = make_rounded_card_mask(out_w, out_h, card_top, radius)

    # Border overlay ring around top & sides of card (drawn UNDER popped-out head!)
    border_ring = np.zeros((out_h, out_w), dtype=np.uint8)
    inner_mask = make_rounded_card_mask(out_w - 4, out_h - 2, card_top + 2, max(1, radius - 2))
    inner_full = np.zeros((out_h, out_w), dtype=np.uint8)
    inner_full[0 : out_h - 2, 2 : out_w - 2] = inner_mask
    border_ring = cv2.subtract(card_mask, inner_full)

    if preview_png:
        ok, frame = cap.read()
        if not ok:
            raise RuntimeError(f"Cannot read {inp}")
        rgba = _compose_frame(frame, session, out_w, out_h, scaled_h, y0, card_top, card_mask, border_ring)
        # Composite onto navy test canvas so we clearly inspect pop-out + chin framing
        bg = np.full((out_h, out_w, 3), (23, 12, 7), dtype=np.uint8)  # BGR navy
        a = rgba[:, :, 3:4].astype(np.float32) / 255.0
        comp = (rgba[:, :, :3].astype(np.float32) * a + bg.astype(np.float32) * (1.0 - a)).astype(np.uint8)
        cv2.imwrite(str(preview_png), comp)
        cap.release()
        print(f"PREVIEW -> {preview_png} (src={src_w}x{src_h}, scaled={out_w}x{scaled_h}, y0={y0})")
        return

    out_webm.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{out_w}x{out_h}", "-r", f"{fps:.6f}", "-i", "-",
        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24",
        "-deadline", "realtime", "-cpu-used", "6", "-auto-alt-ref", "0", "-an",
        str(out_webm),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    idx = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            rgba = _compose_frame(frame, session, out_w, out_h, scaled_h, y0, card_top, card_mask, border_ring)
            # OpenCV is BGRA -> ffmpeg expects RGBA
            rgba_out = cv2.cvtColor(rgba, cv2.COLOR_BGRA2RGBA)
            proc.stdin.write(rgba_out.tobytes())
            idx += 1
    finally:
        cap.release()
        if proc.stdin:
            proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg VP9 alpha failed with exit {ret}")
    print(f"OK {out_webm.name} ({idx} frames, {out_w}x{out_h} yuva420p)", flush=True)


def _compose_frame(frame, session, out_w, out_h, scaled_h, y0, card_top, card_mask, border_ring):
    resized = cv2.resize(frame, (out_w, scaled_h), interpolation=cv2.INTER_AREA)
    crop = resized[y0 : y0 + out_h, 0:out_w].copy()

    # Run neural human portrait segmentation at U2Net's native 320px width (fast & crisp)
    small_rgb = cv2.cvtColor(cv2.resize(crop, (320, 304), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
    person_mask_small = remove(Image.fromarray(small_rgb), session=session, only_mask=True)
    person_alpha = cv2.resize(np.array(person_mask_small), (out_w, out_h), interpolation=cv2.INTER_LINEAR)

    # Clean slight low-alpha dust above card_top so LED glow stays 0% alpha while hair stays crisp
    top_band = person_alpha[: card_top + 12, :].astype(np.float32)
    top_band = np.clip((top_band - 32.0) * (255.0 / 195.0), 0, 255).astype(np.uint8)
    top_band = cv2.GaussianBlur(top_band, (3, 3), 0)
    person_alpha[: card_top + 12, :] = top_band

    # Draw subtle warm-amber border ring ONLY where person is NOT overlapping (so hair sits IN FRONT of border!)
    border_visible = (border_ring.astype(np.float32) / 255.0) * (1.0 - person_alpha.astype(np.float32) / 255.0) * 0.48
    amber_bgr = np.array([91, 155, 232], dtype=np.float32)  # #E89B5B in BGR
    for c in range(3):
        crop[:, :, c] = np.clip(
            crop[:, :, c].astype(np.float32) * (1.0 - border_visible) + amber_bgr[c] * border_visible,
            0, 255
        ).astype(np.uint8)

    # Final alpha = union(rounded studio card, neural human portrait above card)
    final_alpha = np.maximum(card_mask, person_alpha)
    bgra = np.dstack([crop, final_alpha])
    return bgra


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+", type=pathlib.Path)
    ap.add_argument("--out-dir", type=pathlib.Path, required=True)
    ap.add_argument("--crop-y", type=float, default=0.14)
    ap.add_argument("--card-top", type=int, default=145)
    ap.add_argument("--preview", type=pathlib.Path, default=None)
    args = ap.parse_args()

    session = new_session("u2net_human_seg")
    for inp in args.inputs:
        out_webm = args.out_dir / (inp.stem.replace("_clean", "_pip") + ".webm")
        process_clip(
            inp,
            out_webm,
            session=session,
            crop_y_frac=args.crop_y,
            card_top=args.card_top,
            preview_png=args.preview,
        )


if __name__ == "__main__":
    main()
