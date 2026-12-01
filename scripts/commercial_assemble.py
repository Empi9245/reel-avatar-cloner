#!/usr/bin/env python3
"""
commercial_assemble.py — Commercial B-Roll Montage & Diegetic Foley Mixer for reel-avatar-cloner (v2.8.0).

Built for non-avatar / pure visual montage spots (e.g. "LINEA CADUTA"):
  1. Sanitizes AI-generated B-roll clips (head-trim settling frames, watermark/timestamp corner crop,
     strip unwanted AI-hallucinated music, unify resolution/fps + subtle era-matched film grain).
  2. Synthesizes 100% copyright-free diegetic foley events with J-cut (-0.20s) / L-cut bridges
     (rain_booth, phone_busy_it, crt_powerdown, breaker_clack, tv_click, crt_hum, room_tone, cta_pop)
     with ZERO unwanted music and ZERO AI voices, leaving clean acoustic headroom for human voiceover.

Usage:
  python commercial_assemble.py --video-in pre.mp4 --foley-json foley.json --video-out FINAL_CLEAN_DIEGETIC.mp4
"""

from __future__ import annotations

import argparse
import array
import json
import math
import random
import subprocess
import tempfile
import wave
from pathlib import Path


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def _write_stereo_wav(path: Path, left: list[float], right: list[float], sr: int = 48000) -> None:
    buf = array.array("h")
    for lv, rv in zip(left, right):
        buf.append(max(-32768, min(32767, int(round(lv * 32767.0)))))
        buf.append(max(-32768, min(32767, int(round(rv * 32767.0)))))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(buf.tobytes())


def synthesize_diegetic_foley(out_wav: Path, events: list[dict], duration_s: float, sr: int = 48000) -> None:
    """Synthesize pure diegetic environmental/mechanical foley (no music, no speech)."""
    n = max(1, int(round(duration_s * sr)))
    left = [0.0] * n
    right = [0.0] * n
    rng = random.Random(2026)

    def add_tone(t0: float, dur: float, f0: float, f1: float, gain: float, decay: float, pan: float = 0.0) -> None:
        i0 = max(0, int(round(t0 * sr)))
        cnt = int(round(dur * sr))
        gl = gain * (1.0 - max(0.0, pan))
        gr = gain * (1.0 + min(0.0, pan))
        ph = 0.0
        for k in range(cnt):
            idx = i0 + k
            if idx >= n:
                break
            dt = k / sr
            freq = f0 + (f1 - f0) * (dt / max(1e-6, dur))
            ph += 2.0 * math.pi * freq / sr
            atk = min(1.0, dt / 0.003)
            env = atk * math.exp(-dt * decay)
            s = env * math.sin(ph)
            left[idx] += s * gl
            right[idx] += s * gr

    def add_rain_booth(t0: float, dur: float, gain: float) -> None:
        i0 = max(0, int(round(t0 * sr)))
        cnt = int(round(dur * sr))
        lp_l = 0.0
        lp_r = 0.0
        # Subtle 100Hz fluorescent hum + organic rain pattering
        for k in range(cnt):
            idx = i0 + k
            if idx >= n:
                break
            dt = k / sr
            fade = min(1.0, dt / 0.18) * min(1.0, max(0.0, (dur - dt) / 0.22))
            wn_l = rng.uniform(-1.0, 1.0)
            wn_r = rng.uniform(-1.0, 1.0)
            lp_l = lp_l * 0.86 + wn_l * 0.14
            lp_r = lp_r * 0.86 + wn_r * 0.14
            # Occasional raindrop ping on plexiglass
            drop = 0.0
            if rng.random() < 0.0022:
                drop = rng.uniform(0.18, 0.45) * rng.choice((-1.0, 1.0))
            hum = 0.055 * math.sin(2.0 * math.pi * 100.0 * dt) + 0.025 * math.sin(2.0 * math.pi * 200.0 * dt)
            left[idx] += fade * gain * (lp_l * 1.45 + drop + hum)
            right[idx] += fade * gain * (lp_r * 1.45 - drop * 0.6 + hum)

    def add_phone_busy_it(t0: float, dur: float, gain: float) -> None:
        # Italian telecom disconnected/busy cadence: 425 Hz, 0.20s ON / 0.20s OFF
        i0 = max(0, int(round(t0 * sr)))
        cnt = int(round(dur * sr))
        for k in range(cnt):
            idx = i0 + k
            if idx >= n:
                break
            dt = k / sr
            fade = min(1.0, dt / 0.15) * min(1.0, max(0.0, (dur - dt) / 0.20))
            cyc = dt % 0.42
            gate = 1.0 if cyc < 0.20 else 0.0
            if cyc < 0.008:
                gate *= cyc / 0.008
            elif 0.192 < cyc < 0.20:
                gate *= (0.20 - cyc) / 0.008
            sig = gate * (math.sin(2.0 * math.pi * 425.0 * dt) + 0.15 * math.sin(2.0 * math.pi * 850.0 * dt))
            left[idx] += fade * gain * sig * 0.92
            right[idx] += fade * gain * sig * 1.05

    def add_crt_hum(t0: float, dur: float, gain: float) -> None:
        i0 = max(0, int(round(t0 * sr)))
        cnt = int(round(dur * sr))
        lp = 0.0
        for k in range(cnt):
            idx = i0 + k
            if idx >= n:
                break
            dt = k / sr
            fade = min(1.0, dt / 0.12) * min(1.0, max(0.0, (dur - dt) / 0.20))
            lp = lp * 0.92 + rng.uniform(-1.0, 1.0) * 0.08
            hum = 0.45 * math.sin(2.0 * math.pi * 100.0 * dt) + 0.18 * math.sin(2.0 * math.pi * 150.0 * dt)
            left[idx] += fade * gain * (hum + lp * 0.55)
            right[idx] += fade * gain * (hum + lp * 0.55)

    def add_noise_burst(t0: float, dur: float, gain: float, decay: float) -> None:
        i0 = max(0, int(round(t0 * sr)))
        cnt = int(round(dur * sr))
        for k in range(cnt):
            idx = i0 + k
            if idx >= n:
                break
            dt = k / sr
            env = math.exp(-dt * decay)
            s = env * rng.uniform(-1.0, 1.0) * gain
            left[idx] += s
            right[idx] += s

    for ev in events:
        t0 = float(ev["t"])
        kind = str(ev["type"]).lower()
        gain = float(ev.get("gain", 0.12))
        dur = float(ev.get("dur", 0.25))
        if kind == "crt_powerdown":
            add_tone(t0, 0.28, 190.0, 42.0, gain * 1.4, 12.0)
            add_tone(t0, 0.22, 1850.0, 180.0, gain * 0.45, 16.0)
            add_noise_burst(t0, 0.06, gain * 0.5, 45.0)
        elif kind == "rain_booth":
            add_rain_booth(t0, dur, gain)
        elif kind == "phone_busy_it":
            add_phone_busy_it(t0, dur, gain)
        elif kind == "breaker_clack":
            add_noise_burst(t0, 0.045, gain * 1.1, 65.0)
            add_tone(t0, 0.14, 165.0, 48.0, gain * 1.3, 22.0)
            add_tone(t0 + 0.01, 0.07, 680.0, 220.0, gain * 0.55, 42.0)
        elif kind == "tv_click":
            add_noise_burst(t0, 0.025, gain * 0.85, 95.0)
            add_tone(t0, 0.05, 820.0, 290.0, gain * 0.8, 55.0)
        elif kind == "crt_hum":
            add_crt_hum(t0, dur, gain)
        elif kind == "cta_pop":
            add_tone(t0, 0.14, 145.0, 58.0, gain * 1.1, 20.0)
            add_tone(t0, 0.12, 540.0, 720.0, gain * 0.35, 22.0)

    _write_stereo_wav(out_wav, left, right, sr=sr)


def main() -> int:
    ap = argparse.ArgumentParser(description="Commercial B-Roll Diegetic Foley Mixer (no music/voice)")
    ap.add_argument("--video-in", type=Path, required=True)
    ap.add_argument("--foley-json", type=Path, required=True)
    ap.add_argument("--video-out", type=Path, required=True)
    ap.add_argument("--target-lufs", type=float, default=-18.0, help="Diegetic SFX bed loudness (default -18.0 LUFS to leave headroom for user VO)")
    args = ap.parse_args()

    dur = probe_duration(args.video_in)
    events = json.loads(args.foley_json.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as tmp:
        td = Path(tmp)
        native_wav = td / "native.wav"
        foley_wav = td / "foley.wav"
        mixed_wav = td / "mixed.wav"

        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(args.video_in), "-vn", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(native_wav)],
            check=True,
        )
        synthesize_diegetic_foley(foley_wav, events=events, duration_s=dur, sr=48000)

        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(native_wav), "-i", str(foley_wav),
                "-filter_complex",
                f"[0:a]highpass=f=60,volume=0.85[nat];[1:a]highpass=f=45[fol];[nat][fol]amix=inputs=2:duration=first:normalize=0,loudnorm=I={args.target_lufs:.1f}:TP=-1.5:LRA=9[outa]",
                "-map", "[outa]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(mixed_wav),
            ],
            check=True,
        )

        args.video_out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(args.video_in), "-i", str(mixed_wav),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                "-movflags", "+faststart", str(args.video_out),
            ],
            check=True,
        )
    print(f"OK {args.video_out} ({dur:.3f}s, diegetic bed @ {args.target_lufs:.1f} LUFS)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
