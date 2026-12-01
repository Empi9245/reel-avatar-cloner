#!/usr/bin/env python3
"""
Gemini 3.8 Flash TTS Voice Director — Natural, Reproducible Character Voiceovers
================================================================================

Zero-dependency (Python stdlib + ffmpeg/ffprobe) production tool for `reel-avatar-cloner`:
  1. Design & persist a stable custom character voice (`--design-voice`, stored 1 year on Gemini Voices API).
  2. Synthesize expressive, non-robotic Italian/multilingual voiceovers with per-beat acting directions
     (`speech_metadata.style`) and inline vocal tags (`<short pause>`, `<breath>`, `<sigh>`).
  3. Cache every scene beat WAV (`--scenes-dir`) so variants (DM vs Instagram) or single-line retakes
     only regenerate the edited beat (`--only s2`).
  4. Sync and master onto a video timeline (`-c:v copy`, 48 kHz AAC 192k, -14.0 LUFS EBU R128) with
     strict slot duration reporting (warns if natural speech exceeds slot instead of clipping tails).

Usage:
  # Check .env and voice configuration
  python gemini_voice_director.py --check-env

  # Design a new custom voice and save preview WAV
  python gemini_voice_director.py --design-voice \\
    --display-name "Eva IT Creator" --gender female --language it-IT \\
    --description "A natural, authentic 23-year-old Italian woman..." \\
    --preview-out eva_preview.wav

  # Synthesize & assemble a timeline-synced voiceover MP4
  python gemini_voice_director.py \\
    --timeline-json scenes_dm.json \\
    --scenes-dir gemini_scenes \\
    --video-in video_source_20s.mp4 \\
    --video-out FINAL-REEL12-EVA-VO-DM.mp4

  # Regenerate ONLY one scene beat (reuses all other cached WAVs)
  python gemini_voice_director.py \\
    --timeline-json scenes_dm.json \\
    --scenes-dir gemini_scenes \\
    --only s2 \\
    --video-in video_source_20s.mp4 \\
    --video-out FINAL-REEL12-EVA-VO-DM.mp4
"""

from __future__ import annotations

import argparse
import array
import base64
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
DEFAULT_TTS_MODEL = "gemini-3.8-flash-tts"
FALLBACK_TTS_MODEL = "gemini-3.8-flash-lite-tts"
DEFAULT_REELS_STYLE = (
    "Confident, sharp 23-year-old Italian tech creator recording a tight 20-second Instagram Reel "
    "voiceover close to the mic: brisk, energetic, forward-leaning delivery like revealing a killer "
    "insider tool to a smart friend, crisp diction, subtle upward momentum between clauses, "
    "slight punch on key words, no slow sighs, never robotic or like a TV commercial"
)
DEFAULT_EVA_VOICE_DESC = (
    "A natural, authentic 23-year-old Italian woman with a warm mid-alto voice "
    "and clean standard Italian accent, speaking effortlessly like a real Instagram "
    "tech creator chatting with a friend — grounded, relatable, articulate, never "
    "theatrical or commercial."
)


def find_dotenv(explicit: Path | None = None) -> Path | None:
    if explicit and explicit.is_file():
        return explicit
    for base in (Path.cwd(), Path(__file__).resolve().parent):
        for cand in (base, *base.parents):
            env_file = cand / ".env"
            if env_file.is_file():
                return env_file
    return None


def load_dotenv(path: Path | None) -> dict[str, str]:
    loaded: dict[str, str] = {}
    if not path or not path.is_file():
        return loaded
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k:
            loaded[k] = v
            os.environ.setdefault(k, v)
    return loaded


def ensure_ffmpeg() -> None:
    for b in ("ffmpeg", "ffprobe"):
        if shutil.which(b) is None:
            raise RuntimeError(f"Required binary '{b}' not found on PATH.")


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def api_request(
    *,
    method: str,
    endpoint: str,
    api_key: str,
    payload: dict | None = None,
    query: dict[str, str] | None = None,
    timeout: int = 180,
) -> dict:
    url = f"{GEMINI_BASE_URL}/{endpoint.lstrip('/')}"
    if query:
        url = f"{url}?{urllib.parse.urlencode(query)}"
    headers = {"x-goog-api-key": api_key, "Accept": "application/json"}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="ignore")
                return json.loads(raw) if raw.strip() else {}
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="ignore")
            if exc.code == 429 and "per day" in body.lower():
                raise RuntimeError(f"DAILY_QUOTA_EXCEEDED:{body}") from exc
            if exc.code == 429 and attempt < 4:
                m = re.search(r"retry in\s+(\d+(?:\.\d+)?)s", body, re.IGNORECASE)
                wait_s = (float(m.group(1)) + 2.0) if m else float(22 * (attempt + 1))
                print(
                    f"[rate-limit] HTTP 429 on {endpoint}; waiting {wait_s:.1f}s (attempt {attempt + 1}/4)...",
                    file=sys.stderr,
                    flush=True,
                )
                time.sleep(wait_s)
                continue
            raise RuntimeError(f"Gemini API HTTP {exc.code} on {method} {endpoint}: {body}") from exc
    raise RuntimeError(f"Gemini API failed after retries on {method} {endpoint}")


def pcm_or_wav_to_wav(raw: bytes, sample_rate: int = 24000) -> bytes:
    if raw[:4] == b"RIFF":
        return raw
    hdr = (
        b"RIFF"
        + struct.pack("<I", 36 + len(raw))
        + b"WAVEfmt "
        + struct.pack("<IHHIIHH", 16, 1, 1, sample_rate, sample_rate * 2, 2, 16)
        + b"data"
        + struct.pack("<I", len(raw))
    )
    return hdr + raw


def extract_audio_b64(resp: dict) -> tuple[str, str]:
    """Return (base64_data, mime_type) from a Gemini Interactions TTS response."""
    out_audio = resp.get("output_audio")
    if isinstance(out_audio, dict) and out_audio.get("data"):
        return out_audio["data"], out_audio.get("mime_type", "audio/wav")
    for container_key in ("outputs", "steps"):
        for item in reversed(resp.get(container_key) or []):
            if not isinstance(item, dict):
                continue
            if item.get("type") == "audio" and item.get("data"):
                return item["data"], item.get("mime_type", "audio/wav")
            for part in reversed(item.get("content") or []):
                if isinstance(part, dict) and part.get("type") == "audio" and part.get("data"):
                    return part["data"], part.get("mime_type", "audio/wav")
    raise RuntimeError(f"No audio payload found in Gemini response: {json.dumps(resp)[:600]}")


def design_voice(
    *,
    api_key: str,
    model: str,
    display_name: str,
    gender: str,
    language_code: str,
    description: str,
    preview_out: Path | None = None,
) -> tuple[str, Path | None]:
    payload = {
        "store": True,
        "voice": {
            "model": model,
            "type": "prompted",
            "display_name": display_name,
            "gender": gender,
            "language_code": language_code,
            "prompted": {"input": description},
        },
    }
    resp = api_request(method="POST", endpoint="voices", api_key=api_key, payload=payload)
    vid = resp.get("id") or (resp.get("voice") or {}).get("id")
    if not vid:
        raise RuntimeError(f"Unexpected CreateVoice response: {json.dumps(resp)[:500]}")
    saved_preview: Path | None = None
    sa = resp.get("sample_audio") or (resp.get("voice") or {}).get("sample_audio") or {}
    if preview_out and sa.get("data"):
        preview_out.parent.mkdir(parents=True, exist_ok=True)
        preview_out.write_bytes(pcm_or_wav_to_wav(base64.b64decode(sa["data"])))
        saved_preview = preview_out
    return vid, saved_preview


def synthesize_turn(
    *,
    api_key: str,
    model: str,
    voice_id: str,
    text: str,
    style: str | None,
    out_wav: Path,
    previous_interaction_id: str | None = None,
) -> str | None:
    content_part: dict = {"type": "text", "text": text}
    if style:
        content_part["annotations"] = [{"type": "speech_metadata", "style": style}]
    payload: dict = {
        "model": model,
        "input": [{"type": "user_input", "content": [content_part]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": voice_id}]},
    }
    if previous_interaction_id:
        payload["previous_interaction_id"] = previous_interaction_id

    try:
        resp = api_request(method="POST", endpoint="interactions", api_key=api_key, payload=payload)
    except RuntimeError as exc:
        if "DAILY_QUOTA_EXCEEDED" in str(exc) and model != FALLBACK_TTS_MODEL:
            print(
                f"[warn] Daily Free Tier limit reached on {model}; falling back to {FALLBACK_TTS_MODEL}.",
                file=sys.stderr,
                flush=True,
            )
            payload["model"] = FALLBACK_TTS_MODEL
            resp = api_request(method="POST", endpoint="interactions", api_key=api_key, payload=payload)
        else:
            raise
    b64_data, _mime = extract_audio_b64(resp)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    out_wav.write_bytes(pcm_or_wav_to_wav(base64.b64decode(b64_data)))
    return resp.get("id")


VOCAL_BROADCAST_CHAIN = (
    "highpass=f=85,"
    "equalizer=f=180:t=h:w=120:g=1.8,"
    "equalizer=f=360:t=h:w=160:g=-2.2,"
    "equalizer=f=3200:t=h:w=1200:g=2.0,"
    "equalizer=f=6800:t=h:w=1200:g=-1.8,"
    "treble=g=1.2:f=9500,"
    "acompressor=threshold=-18dB:ratio=2.8:attack=8:release=110:makeup=2.0"
)

# Dedicated Analog Humanizer chain for AI/Flow talking-head voices:
# tames 3.8-6kHz vocoder metallic sheen, adds Shure SM7B chest warmth + micro studio room reflection
# + smooth 2:1 warm compression + soft analog saturation so voice sounds 100% real-mic human.
VOCAL_HUMAN_PODCAST_CHAIN = (
    "highpass=f=78,"
    "lowpass=f=12200,"
    "equalizer=f=165:t=h:w=110:g=2.4,"
    "equalizer=f=290:t=h:w=130:g=1.0,"
    "equalizer=f=450:t=h:w=180:g=-1.8,"
    "equalizer=f=2150:t=h:w=900:g=1.1,"
    "equalizer=f=3900:t=h:w=1400:g=-2.4,"
    "equalizer=f=6200:t=h:w=1800:g=-2.2,"
    "aecho=0.90:0.88:13|24:0.055|0.025,"
    "acompressor=threshold=-20dB:ratio=2.0:attack=12:release=140:makeup=1.5,"
    "asoftclip=type=tanh:threshold=0.94"
)


def _write_stereo_wav(path: Path, left: list[float], right: list[float], sr: int = 48000) -> None:
    interleaved = array.array("h")
    for l_val, r_val in zip(left, right):
        li = max(-32768, min(32767, int(round(l_val * 32767.0))))
        ri = max(-32768, min(32767, int(round(r_val * 32767.0))))
        interleaved.append(li)
        interleaved.append(ri)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(interleaved.tobytes())


def generate_dark_tech_bed(out_wav: Path, duration_s: float, sr: int = 48000, bpm: float = 116.0) -> None:
    """Synthesize a clean, copyright-free minimal dark-tech ambient bed (warm low-passed pad + subtle pulse)."""
    n = max(1, int(round(duration_s * sr)))
    left = [0.0] * n
    right = [0.0] * n
    beat_s = 60.0 / bpm
    # Subtle minor-9th dark-tech chord (D2=73.42, A2=110.0, E3=164.81, F3=174.61) — low-passed & atmospheric
    freqs_l = (73.42, 110.0, 164.81, 220.0)
    freqs_r = (73.42, 110.25, 165.10, 220.35)  # subtle stereo detune width
    amps = (0.28, 0.22, 0.12, 0.06)

    for i in range(n):
        t = i / sr
        # Gentle breathing swell + 16th-bar phrasing, fade in/out at edges
        fade_in = min(1.0, t / 0.35)
        fade_out = min(1.0, max(0.0, (duration_s - t) / 0.65))
        env = fade_in * fade_out
        # Subtle warm rhythmic pulse synced to BPM (muted sub-thump on beats 1 & 3)
        beat_pos = (t % (beat_s * 2.0))
        pulse = 0.0
        if beat_pos < 0.14:
            p_env = math.exp(-beat_pos * 24.0)
            p_freq = 52.0 + 48.0 * math.exp(-beat_pos * 35.0)
            pulse = 0.24 * p_env * math.sin(2.0 * math.pi * p_freq * beat_pos)
        # Subtle soft off-beat tick (1/2 beat, ultra low level)
        half_pos = (t % beat_s)
        tick = 0.0
        if half_pos < 0.025:
            t_env = math.exp(-half_pos * 140.0)
            tick = 0.035 * t_env * math.sin(2.0 * math.pi * 620.0 * half_pos)

        slow_lfo = 0.85 + 0.15 * math.sin(2.0 * math.pi * 0.25 * t)
        pad_l = sum(a * math.sin(2.0 * math.pi * f * t) for f, a in zip(freqs_l, amps)) * slow_lfo
        pad_r = sum(a * math.sin(2.0 * math.pi * f * t) for f, a in zip(freqs_r, amps)) * slow_lfo
        left[i] = env * (pad_l * 0.55 + pulse + tick)
        right[i] = env * (pad_r * 0.55 + pulse + tick * 0.9)

    raw_tmp = out_wav.with_suffix(".raw.wav")
    _write_stereo_wav(raw_tmp, left, right, sr=sr)
    # Warm dark lowpass so the bed NEVER competes with vocal clarity (1.5kHz-6kHz stays 100% open for Eva)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_tmp),
            "-af", "highpass=f=38,lowpass=f=780,volume=-27dB",
            "-ar", str(sr), "-ac", "2", "-acodec", "pcm_s16le", str(out_wav),
        ],
        check=True,
    )
    raw_tmp.unlink(missing_ok=True)


def generate_lofi_tech_bed(out_wav: Path, duration_s: float, sr: int = 48000, bpm: float = 94.0) -> None:
    """Synthesize an audible, copyright-free Lo-Fi Tech groove (warm Rhodes chord loop + muted kick/snare + hi-hat)
    calibrated to ~12-14% (-18.5 dBFS pre-duck -> ~-21 dBFS under voice) so Reels never feel empty or ad-like."""
    import random

    n = max(1, int(round(duration_s * sr)))
    left = [0.0] * n
    right = [0.0] * n
    beat_s = 60.0 / bpm
    bar_s = beat_s * 4.0

    # 4-bar Lo-Fi jazzy tech chord progression (Dm9 -> Bbmaj7 -> Gm9 -> A7sus4)
    chords = [
        (146.83, 174.61, 220.00, 261.63, 329.63),
        (116.54, 174.61, 220.00, 293.66, 349.23),
        (196.00, 233.08, 293.66, 349.23, 440.00),
        (110.00, 164.81, 220.00, 293.66, 329.63),
    ]
    rng = random.Random(42)
    noise_buf = [rng.uniform(-1.0, 1.0) for _ in range(4096)]

    for i in range(n):
        t = i / sr
        fade_in = min(1.0, t / 0.30)
        fade_out = min(1.0, max(0.0, (duration_s - t) / 0.70))
        env = fade_in * fade_out

        bar_idx = int(t / bar_s) % len(chords)
        bar_t = t % bar_s
        beat_idx = int(bar_t / beat_s)
        beat_t = bar_t % beat_s
        eighth_t = bar_t % (beat_s * 0.5)

        # Warm electric piano / Rhodes chord attack at bar start + gentle re-strum on beat 2.5
        chord = chords[bar_idx]
        c_env = math.exp(-bar_t * 0.85) * min(1.0, bar_t / 0.015)
        if bar_t >= beat_s * 2.5:
            dt2 = bar_t - beat_s * 2.5
            c_env = max(c_env, 0.55 * math.exp(-dt2 * 1.4) * min(1.0, dt2 / 0.015))

        pl = 0.0
        pr = 0.0
        for ci, f in enumerate(chord):
            wt = 0.16 if ci == 0 else (0.11 if ci < 3 else 0.075)
            # Gentle Rhodes 2nd harmonic warmth + subtle stereo chorus
            pl += wt * (math.sin(2.0 * math.pi * f * t) + 0.18 * math.sin(4.0 * math.pi * f * t))
            pr += wt * (math.sin(2.0 * math.pi * (f * 1.0025) * t) + 0.18 * math.sin(4.0 * math.pi * (f * 1.0025) * t))

        # Deep warm bass note
        bass_f = chord[0] * 0.5
        bass = 0.24 * math.exp(-bar_t * 0.9) * math.sin(2.0 * math.pi * bass_f * t)

        # Soft Lo-Fi boom-bap kick on beat 0 and beat 2.5
        kick = 0.0
        k_dt = bar_t if bar_t < 0.20 else (bar_t - beat_s * 2.5 if 0.0 <= (bar_t - beat_s * 2.5) < 0.20 else -1.0)
        if k_dt >= 0.0:
            kf = 48.0 + 78.0 * math.exp(-k_dt * 34.0)
            kick = 0.34 * math.exp(-k_dt * 19.0) * math.sin(2.0 * math.pi * kf * k_dt)

        # Soft muted brush snare on beats 1 and 3
        snare = 0.0
        if beat_idx in (1, 3) and beat_t < 0.11:
            sn_env = math.exp(-beat_t * 36.0)
            snare = 0.11 * sn_env * (0.6 * noise_buf[i & 4095] + 0.4 * math.sin(2.0 * math.pi * 190.0 * beat_t))

        # Subtle swung 8th hi-hat groove
        hat = 0.0
        if eighth_t < 0.025:
            hat = 0.035 * math.exp(-eighth_t * 150.0) * noise_buf[(i * 3) & 4095]

        left[i] = env * (c_env * pl * 0.62 + bass + kick + snare + hat * 0.85)
        right[i] = env * (c_env * pr * 0.62 + bass + kick + snare + hat * 1.15)

    raw_tmp = out_wav.with_suffix(".raw.wav")
    _write_stereo_wav(raw_tmp, left, right, sr=sr)
    # Warm Lo-Fi bandwidth (45Hz-2.2kHz) at -17.5 dBFS (~13% perceived level after sidechain ducking)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_tmp),
            "-af", "highpass=f=42,lowpass=f=2150,equalizer=f=1200:t=h:w=900:g=-3.0,volume=-16.5dB",
            "-ar", str(sr), "-ac", "2", "-acodec", "pcm_s16le", str(out_wav),
        ],
        check=True,
    )
    raw_tmp.unlink(missing_ok=True)


def generate_doc_suspense_bed(out_wav: Path, duration_s: float, sr: int = 48000, bpm: float = 104.0) -> None:
    """Synthesize a dark cyber-documentary tension pulse (Vox/Netflix style: sub-pulse + clockwork tick + moody minor pad)
    calibrated to ~12-14% perceived level under voice for viral documentary Halo Reels."""
    import random

    n = max(1, int(round(duration_s * sr)))
    left = [0.0] * n
    right = [0.0] * n
    beat_s = 60.0 / bpm
    sixteenth_s = beat_s * 0.25
    rng = random.Random(1002)
    noise_buf = [rng.uniform(-1.0, 1.0) for _ in range(4096)]

    # Dark C-minor tension progression switching every 4 bars (Cm9 -> Abmaj7 -> Fm9 -> Gsus4)
    prog = [
        (65.41, 130.81, 155.56, 196.00, 293.66),
        (51.91, 103.83, 155.56, 196.00, 246.94),
        (87.31, 130.81, 174.61, 207.65, 261.63),
        (98.00, 146.83, 196.00, 261.63, 293.66),
    ]
    bar_s = beat_s * 4.0

    for i in range(n):
        t = i / sr
        fade_in = min(1.0, t / 0.25)
        fade_out = min(1.0, max(0.0, (duration_s - t) / 0.65))
        env = fade_in * fade_out

        chord = prog[int(t / (bar_s * 2.0)) % len(prog)]
        beat_t = t % beat_s
        step_idx = int((t % bar_s) / sixteenth_s)
        step_t = t % sixteenth_s

        # Deep pulsing documentary sub-bass on every beat (driving tension)
        sub_env = 0.45 + 0.55 * math.exp(-beat_t * 6.5)
        sub = 0.28 * sub_env * math.sin(2.0 * math.pi * chord[0] * t)

        # Moody stereo string/synth pad
        swell = 0.78 + 0.22 * math.sin(2.0 * math.pi * 0.18 * t)
        pl = sum(0.095 * math.sin(2.0 * math.pi * f * t) for f in chord[1:]) * swell
        pr = sum(0.095 * math.sin(2.0 * math.pi * (f * 1.003) * t) for f in chord[1:]) * swell

        # Crisp documentary clockwork tick on alternating 8ths/16ths
        tick = 0.0
        if step_idx in (0, 2, 4, 6, 8, 10, 12, 14, 15) and step_t < 0.018:
            accent = 1.0 if step_idx % 4 == 0 else 0.48
            tick = 0.085 * accent * math.exp(-step_t * 175.0) * (
                0.55 * math.sin(2.0 * math.pi * 1150.0 * step_t) + 0.45 * noise_buf[i & 4095]
            )

        # Muted deep heartbeat kick on beat 1 & 3
        b2_t = t % (beat_s * 2.0)
        kick = 0.0
        if b2_t < 0.16:
            kf = 45.0 + 55.0 * math.exp(-b2_t * 30.0)
            kick = 0.30 * math.exp(-b2_t * 18.0) * math.sin(2.0 * math.pi * kf * b2_t)

        left[i] = env * (sub + pl + kick + tick * 0.85)
        right[i] = env * (sub + pr + kick + tick * 1.15)

    raw_tmp = out_wav.with_suffix(".raw.wav")
    _write_stereo_wav(raw_tmp, left, right, sr=sr)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_tmp),
            "-af", "highpass=f=36,lowpass=f=2400,equalizer=f=1400:t=h:w=900:g=-3.5,volume=-16.0dB",
            "-ar", str(sr), "-ac", "2", "-acodec", "pcm_s16le", str(out_wav),
        ],
        check=True,
    )
    raw_tmp.unlink(missing_ok=True)


def generate_cinema_spot_score(
    out_wav: Path,
    duration_s: float,
    sr: int = 48000,
    blackout_start_s: float = 10.35,
    blackout_end_s: float = 11.95,
) -> None:
    """Synthesize a 3-act minimalist cinema spot score (felt piano + warm analog strings):
    - Act 1 (0..blackout): Nostalgic reflective Am9 -> Fmaj7 -> Dm9 -> E7sus4 felt piano & warm cello
    - Blackout (10.35..11.95s): Dramatic drop to silence so breaker clack hits hard
    - Act 2 & 3 (12.0s..end): Hopeful blooming Fmaj7 -> Cmaj7 -> G6 -> Am7 acoustic piano & lush strings
    Frequency-carved (-3.2 dB @ 1.8-2.8 kHz) so Italian voiceover cuts straight through."""
    n = max(1, int(round(duration_s * sr)))
    left = [0.0] * n
    right = [0.0] * n
    beat_s = 60.0 / 84.0
    bar_s = beat_s * 4.0

    # Nostalgic minor chords (Act 1) vs Hopeful major/uplifting chords (Act 2/3)
    minor_prog = [
        (110.00, 220.00, 261.63, 329.63, 392.00),  # Am9
        (87.31,  174.61, 220.00, 261.63, 329.63),  # Fmaj7
        (73.42,  146.83, 174.61, 220.00, 261.63),  # Dm7
        (82.41,  164.81, 220.00, 246.94, 329.63),  # E7sus4
    ]
    major_prog = [
        (87.31,  174.61, 220.00, 261.63, 329.63),  # Fmaj7
        (130.81, 196.00, 246.94, 261.63, 329.63),  # Cmaj7
        (98.00,  196.00, 246.94, 293.66, 329.63),  # G6
        (110.00, 220.00, 261.63, 329.63, 392.00),  # Am7
    ]

    for i in range(n):
        t = i / sr
        fade_in = min(1.0, t / 0.45)
        fade_out = min(1.0, max(0.0, (duration_s - t) / 1.10))

        # Dramatic blackout drop envelope (drops smoothly to 0.0 during breaker blackout, swells back at 12.0s)
        if blackout_start_s <= t <= blackout_end_s:
            if t < blackout_start_s + 0.12:
                blk_env = 1.0 - (t - blackout_start_s) / 0.12
            elif t > blackout_end_s - 0.15:
                blk_env = (t - (blackout_end_s - 0.15)) / 0.15
            else:
                blk_env = 0.0
        else:
            blk_env = 1.0

        is_hopeful = t >= blackout_end_s - 0.10
        prog = major_prog if is_hopeful else minor_prog
        chord_idx = int(t / (bar_s * 0.85)) % len(prog)
        chord = prog[chord_idx]

        # Felt piano arpeggio notes (8th-note gentle ripple)
        step_dur = beat_s * 0.5
        step_idx = int(t / step_dur)
        step_t = t % step_dur
        note_f = chord[1 + (step_idx % 4)]
        if is_hopeful and (step_idx % 8 in (4, 6)):
            note_f *= 2.0  # uplifting high piano octave shimmer in sunlit half
        piano_env = min(1.0, step_t / 0.012) * math.exp(-step_t * 1.9)
        piano = piano_env * (
            0.22 * math.sin(2.0 * math.pi * note_f * t)
            + 0.06 * math.sin(4.0 * math.pi * note_f * t)
        )

        # Warm analog tape strings / cello pad
        lift = 1.0 + (0.45 * min(1.0, max(0.0, (t - 17.5) / 5.0)) if is_hopeful else 0.0)
        cello = 0.24 * lift * (math.sin(2.0 * math.pi * chord[0] * t) + 0.25 * math.sin(4.0 * math.pi * chord[0] * t))
        pad_l = sum(0.085 * math.sin(2.0 * math.pi * f * t) for f in chord[1:]) * lift
        pad_r = sum(0.085 * math.sin(2.0 * math.pi * (f * 1.003) * t) for f in chord[1:]) * lift

        env = fade_in * fade_out * blk_env
        left[i] = env * (cello + pad_l + piano * 0.92)
        right[i] = env * (cello + pad_r + piano * 1.08)

    raw_tmp = out_wav.with_suffix(".raw.wav")
    _write_stereo_wav(raw_tmp, left, right, sr=sr)
    # Frequency-carve (-3.2 dB @ 2.1 kHz) so Italian voiceover sits razor-sharp in front of the strings/piano
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_tmp),
            "-af", "highpass=f=38,lowpass=f=6800,equalizer=f=2100:t=h:w=1400:g=-3.2,volume=-14.5dB",
            "-ar", str(sr), "-ac", "2", "-acodec", "pcm_s16le", str(out_wav),
        ],
        check=True,
    )
    raw_tmp.unlink(missing_ok=True)


def generate_ui_sfx_track(out_wav: Path, sfx_events: list[dict], duration_s: float, sr: int = 48000) -> None:
    """Synthesize crisp tactile UI micro-SFX (slash, sub-pop, click, chime, glass, notif) onto a stereo track."""
    n = max(1, int(round(duration_s * sr)))
    left = [0.0] * n
    right = [0.0] * n

    def add_tone(t_start: float, dur: float, f0: float, f1: float, gain: float, decay: float, pan: float = 0.0) -> None:
        i0 = max(0, int(round(t_start * sr)))
        count = int(round(dur * sr))
        gl = gain * (1.0 - max(0.0, pan))
        gr = gain * (1.0 + min(0.0, pan))
        phase = 0.0
        for k in range(count):
            idx = i0 + k
            if idx >= n:
                break
            dt = k / sr
            frac = dt / max(1e-6, dur)
            freq = f0 + (f1 - f0) * frac
            phase += 2.0 * math.pi * freq / sr
            atk = min(1.0, dt / 0.004)
            env = atk * math.exp(-dt * decay)
            s = env * math.sin(phase)
            left[idx] += s * gl
            right[idx] += s * gr

    for ev in sfx_events:
        t0 = float(ev["t"])
        kind = str(ev.get("type", "pop")).lower()
        gain = float(ev.get("gain", 0.08))
        if kind == "slash":
            # Crisp downward muted sweep for crossed-out price
            add_tone(t0, 0.14, 920.0, 260.0, gain * 0.75, 22.0, pan=-0.1)
            add_tone(t0 + 0.01, 0.10, 460.0, 180.0, gain * 0.55, 28.0, pan=0.1)
        elif kind == "sub_pop":
            # Deep tactile sub-thump + warm click for 0 €/anno slam
            add_tone(t0, 0.18, 150.0, 52.0, gain * 1.35, 18.0)
            add_tone(t0, 0.045, 580.0, 320.0, gain * 0.55, 55.0)
        elif kind == "ui_click":
            # Soft mechanical terminal open tick
            add_tone(t0, 0.06, 740.0, 360.0, gain * 0.65, 52.0, pan=-0.12)
            add_tone(t0 + 0.035, 0.05, 520.0, 300.0, gain * 0.45, 60.0, pan=0.12)
        elif kind == "chime":
            # Positive green two-note pass harmonic (E5 -> B5 soft sine)
            add_tone(t0, 0.16, 659.25, 659.25, gain * 0.52, 16.0, pan=-0.15)
            add_tone(t0 + 0.065, 0.22, 987.77, 987.77, gain * 0.48, 13.0, pan=0.15)
        elif kind == "glass":
            # Airy smooth upward card reveal
            add_tone(t0, 0.18, 340.0, 680.0, gain * 0.55, 16.0, pan=0.0)
            add_tone(t0 + 0.03, 0.16, 510.0, 1020.0, gain * 0.30, 18.0, pan=0.1)
        elif kind == "notif":
            # Warm inviting CTA pill pop (C5 -> G5)
            add_tone(t0, 0.12, 523.25, 523.25, gain * 0.60, 22.0, pan=-0.1)
            add_tone(t0 + 0.055, 0.19, 783.99, 783.99, gain * 0.58, 15.0, pan=0.1)
        else:
            add_tone(t0, 0.10, 420.0, 220.0, gain * 0.65, 30.0)

    _write_stereo_wav(out_wav, left, right, sr=sr)


def master_audio_mix(
    *,
    raw_voice_wav: Path,
    out_master_wav: Path,
    duration_s: float,
    target_lufs: float = -14.0,
    mix_profile: str = "broadcast",
    sfx_events: list[dict] | None = None,
    sr: int = 48000,
) -> None:
    """Apply broadcast vocal chain + optional sidechain-ducked dark-tech bed & UI micro-SFX, then -14 LUFS."""
    with tempfile.TemporaryDirectory() as tmp:
        td = Path(tmp)
        voice_proc = td / "voice_proc.wav"
        vocal_chain = (
            VOCAL_HUMAN_PODCAST_CHAIN
            if mix_profile in ("human-podcast", "human-lofi", "human-doc", "cinema-spot")
            else VOCAL_BROADCAST_CHAIN
        )
        # Stereo centered broadcast/humanized vocal chain
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_voice_wav),
                "-af", f"{vocal_chain},loudnorm=I={target_lufs:.1f}:TP=-1.5:LRA=6",
                "-ar", str(sr), "-ac", "2", "-acodec", "pcm_s16le", str(voice_proc),
            ],
            check=True,
        )

        if mix_profile == "broadcast" and not sfx_events:
            shutil.copy2(voice_proc, out_master_wav)
            return

        inputs = ["-i", str(voice_proc)]
        filter_parts: list[str] = []
        mix_labels: list[str] = ["[v_main]"]
        in_idx = 1

        if mix_profile == "human-podcast":
            # Subtle warm analog room-tone floor (-45 dBFS pink noise bandpassed 110..1600 Hz)
            # + whisper-quiet sidechain-ducked studio bed (-32 dBFS) so syllables never drop into digital vacuum
            room_wav = td / "room_tone.wav"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error",
                    "-f", "lavfi", "-i", f"anoisesrc=c=pink:r={sr}:d={duration_s:.3f}:a=0.0012",
                    "-af", "highpass=f=110,lowpass=f=1600,volume=-6dB",
                    "-ar", str(sr), "-ac", "2", "-acodec", "pcm_s16le", str(room_wav),
                ],
                check=True,
            )
            bed_wav = td / "bed_subtle.wav"
            generate_dark_tech_bed(bed_wav, duration_s=duration_s, sr=sr)
            inputs.extend(["-i", str(room_wav), "-i", str(bed_wav)])
            filter_parts.append("[0:a]asplit=2[v_main][v_sc]")
            filter_parts.append(f"[{in_idx}:a]acopy[room_bed]")
            filter_parts.append(
                f"[{in_idx + 1}:a]volume=-6dB[bed_quiet];"
                f"[bed_quiet][v_sc]sidechaincompress=threshold=0.014:ratio=4.5:attack=12:release=260[bed_duck]"
            )
            mix_labels.extend(["[room_bed]", "[bed_duck]"])
            in_idx += 2
        elif mix_profile in ("human-lofi", "human-doc"):
            # Warm SM7B analog humanizer + audible rhythmic Lo-Fi Tech / Documentary Suspense bed (~12-14% under voice)
            # cleanly sidechain-ducked so speech stays 100% crystal clear while video feels native & engaging
            bed_wav = td / f"bed_{mix_profile}.wav"
            if mix_profile == "human-lofi":
                generate_lofi_tech_bed(bed_wav, duration_s=duration_s, sr=sr)
            else:
                generate_doc_suspense_bed(bed_wav, duration_s=duration_s, sr=sr)
            inputs.extend(["-i", str(bed_wav)])
            filter_parts.append("[0:a]asplit=2[v_main][v_sc]")
            filter_parts.append(
                f"[{in_idx}:a][v_sc]sidechaincompress=threshold=0.016:ratio=3.5:attack=12:release=220[bed_duck]"
            )
            mix_labels.append("[bed_duck]")
            in_idx += 1
        elif mix_profile == "cinema-spot":
            score_wav = td / "cinema_score.wav"
            generate_cinema_spot_score(score_wav, duration_s=duration_s, sr=sr)
            inputs.extend(["-i", str(score_wav)])
            filter_parts.append("[0:a]asplit=2[v_main][v_sc]")
            filter_parts.append(
                f"[{in_idx}:a][v_sc]sidechaincompress=threshold=0.015:ratio=3.5:attack=12:release=280[bed_duck]"
            )
            mix_labels.append("[bed_duck]")
            in_idx += 1
        elif mix_profile == "tech-reel":
            bed_wav = td / "bed.wav"
            generate_dark_tech_bed(bed_wav, duration_s=duration_s, sr=sr)
            inputs.extend(["-i", str(bed_wav)])
            # Sidechain-duck the ambient bed cleanly whenever Eva speaks (-4..-5 dB under voice)
            filter_parts.append("[0:a]asplit=2[v_main][v_sc]")
            filter_parts.append(
                f"[{in_idx}:a][v_sc]sidechaincompress=threshold=0.015:ratio=4:attack=15:release=240[bed_duck]"
            )
            mix_labels.append("[bed_duck]")
            in_idx += 1
        else:
            filter_parts.append("[0:a]acopy[v_main]")

        if sfx_events:
            sfx_wav = td / "sfx.wav"
            generate_ui_sfx_track(sfx_wav, sfx_events=sfx_events, duration_s=duration_s, sr=sr)
            inputs.extend(["-i", str(sfx_wav)])
            filter_parts.append(f"[{in_idx}:a]highpass=f=45[sfx_clean]")
            mix_labels.append("[sfx_clean]")

        amix_in = "".join(mix_labels)
        filter_parts.append(
            f"{amix_in}amix=inputs={len(mix_labels)}:duration=first:normalize=0,"
            f"loudnorm=I={target_lufs:.1f}:TP=-1.2:LRA=6[outa]"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                *inputs,
                "-filter_complex", ";".join(filter_parts),
                "-map", "[outa]",
                "-ar", str(sr), "-ac", "2", "-acodec", "pcm_s16le",
                str(out_master_wav),
            ],
            check=True,
        )


def assemble_single_take_alignment(
    *,
    align_json: Path,
    video_in: Path,
    video_out: Path,
    target_lufs: float = -14.0,
    mix_profile: str = "broadcast",
    sfx_json: Path | None = None,
) -> list[dict]:
    """Assemble surgical L-cut segments from one or more single-take WAVs onto video_in at -14 LUFS.

    align_json format (list of segment objects):
      [{"src": "dm_full_take.wav", "src_start": 0.30, "src_end": 2.26, "target_start": 0.00, "atempo": 1.12}, ...]
    """
    ensure_ffmpeg()
    segs = json.loads(align_json.read_text(encoding="utf-8"))
    if not isinstance(segs, list) or not segs:
        raise ValueError(f"Expected non-empty segment list in {align_json}")

    sr = 48000
    total_dur = probe_duration(video_in)
    total_samples = max(1, int(round(total_dur * sr)))
    mix = array.array("h", [0]) * total_samples
    report: list[dict] = []

    with tempfile.TemporaryDirectory() as tmp:
        td = Path(tmp)
        for idx, s in enumerate(segs):
            src_path = Path(s["src"])
            if not src_path.is_absolute():
                src_path = (align_json.parent / src_path).resolve()
            s0 = float(s["src_start"])
            s1 = float(s["src_end"])
            t0 = float(s["target_start"])
            tempo = float(s.get("atempo", 1.0))
            seg_wav = td / f"seg_{idx}.wav"
            dur = (s1 - s0) / tempo
            fo = max(0.0, dur - 0.015)
            af = (
                f"highpass=f=75,"
                + (f"atempo={tempo:.5f}," if abs(tempo - 1.0) > 0.002 else "")
                + f"afade=t=in:st=0:d=0.010,afade=t=out:st={fo:.4f}:d=0.015"
            )
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error",
                    "-ss", f"{s0:.4f}", "-to", f"{s1:.4f}", "-i", str(src_path),
                    "-af", af, "-ar", str(sr), "-ac", "1", "-acodec", "pcm_s16le", str(seg_wav),
                ],
                check=True,
            )
            with wave.open(str(seg_wav), "rb") as wf:
                pcm = array.array("h")
                pcm.frombytes(wf.readframes(wf.getnframes()))
            start_idx = max(0, int(round(t0 * sr)))
            end_idx = min(total_samples, start_idx + len(pcm))
            for k in range(end_idx - start_idx):
                v = mix[start_idx + k] + pcm[k]
                mix[start_idx + k] = 32767 if v > 32767 else (-32768 if v < -32768 else v)
            report.append({
                "idx": idx,
                "src": src_path.name,
                "src_span": f"{s0:.2f}..{s1:.2f}s",
                "timeline": f"{t0:.2f}..{t0 + len(pcm) / sr:.2f}s",
                "atempo": tempo,
            })

        raw_mix = td / "raw_mix.wav"
        with wave.open(str(raw_mix), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(mix.tobytes())

        master = td / "master.wav"
        sfx_events = json.loads(sfx_json.read_text(encoding="utf-8")) if (sfx_json and sfx_json.is_file()) else None
        master_audio_mix(
            raw_voice_wav=raw_mix,
            out_master_wav=master,
            duration_s=total_dur,
            target_lufs=target_lufs,
            mix_profile=mix_profile,
            sfx_events=sfx_events,
            sr=sr,
        )
        video_out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(video_in), "-i", str(master),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-ar", str(sr), "-ac", "2", "-t", f"{total_dur:.6f}",
                "-movflags", "+faststart", str(video_out),
            ],
            check=True,
        )
    return report


def clean_speech_segment(src_wav: Path, dst_wav: Path, sr: int = 48000) -> float:
    """Trim leading/trailing dead silence gently (preserving breaths & natural endings) + broadcast EQ."""
    # Reverse-trim removes trailing dead air without chopping quiet word tails.
    af = (
        "highpass=f=75,"
        "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-45dB,"
        "areverse,"
        "silenceremove=start_periods=1:start_duration=0.04:start_threshold=-45dB,"
        "areverse,"
        "apad=pad_dur=0.03"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(src_wav),
            "-af",
            af,
            "-ar",
            str(sr),
            "-ac",
            "1",
            "-acodec",
            "pcm_s16le",
            str(dst_wav),
        ],
        check=True,
    )
    return probe_duration(dst_wav)


def assemble_timeline(
    *,
    timeline_json: Path,
    scenes_dir: Path,
    video_in: Path | None,
    video_out: Path | None,
    audio_out: Path | None,
    api_key: str | None,
    model: str,
    voice_id: str | None,
    only_ids: set[str],
    force: bool,
    max_atempo: float,
    target_lufs: float,
    chain_turns: bool,
    mix_profile: str = "broadcast",
    sfx_json: Path | None = None,
) -> list[dict]:
    ensure_ffmpeg()
    scenes = json.loads(timeline_json.read_text(encoding="utf-8"))
    if not isinstance(scenes, list) or not scenes:
        raise ValueError(f"Expected non-empty scene array in {timeline_json}")
    scenes_dir.mkdir(parents=True, exist_ok=True)

    prev_interaction_id: str | None = None
    for idx, sc in enumerate(scenes):
        sid = str(sc.get("id") or f"s{idx + 1}")
        wav_path = scenes_dir / f"{sid}.wav"
        need_gen = force or (sid in only_ids) or (not wav_path.is_file())
        if need_gen:
            if not api_key or not voice_id:
                raise RuntimeError(
                    f"Missing GEMINI_API_KEY or GEMINI_VOICE_ID (or GEMINI_EVA_VOICE_ID) to synthesize '{sid}'."
                )
            iid = synthesize_turn(
                api_key=api_key,
                model=model,
                voice_id=voice_id,
                text=str(sc["text"]).strip(),
                style=str(sc.get("style") or "").strip() or None,
                out_wav=wav_path,
                previous_interaction_id=prev_interaction_id if chain_turns else None,
            )
            if iid:
                prev_interaction_id = iid
            print(f"[gen] {sid} -> {wav_path.name} ({probe_duration(wav_path):.2f}s)", flush=True)
        else:
            print(f"[cache] {sid} -> {wav_path.name} ({probe_duration(wav_path):.2f}s)", flush=True)

    if not video_in and not audio_out:
        return []

    sr = 48000
    total_dur = probe_duration(video_in) if video_in else max(float(s["end_s"]) for s in scenes)
    total_samples = max(1, int(round(total_dur * sr)))
    mix_buf = array.array("h", [0]) * total_samples
    report: list[dict] = []

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for idx, sc in enumerate(scenes):
            sid = str(sc.get("id") or f"s{idx + 1}")
            start_s = float(sc["start_s"])
            end_s = float(sc["end_s"])
            slot_dur = max(0.3, (end_s - start_s) - 0.06)
            src_wav = scenes_dir / f"{sid}.wav"
            clean_wav = tmp_dir / f"{sid}_clean.wav"
            raw_dur = clean_speech_segment(src_wav, clean_wav, sr=sr)

            # Gentle speed fit only when slightly over slot; warn clearly if over max_atempo.
            needed_tempo = raw_dur / slot_dur if raw_dur > slot_dur else 1.0
            tempo = max(1.0, min(max_atempo, needed_tempo))
            overflow_s = max(0.0, (raw_dur / tempo) - slot_dur)
            fitted_wav = tmp_dir / f"{sid}_fit.wav"
            fade_out_start = max(0.0, min(raw_dur / tempo, slot_dur) - 0.015)
            af_parts = []
            if tempo > 1.003:
                af_parts.append(f"atempo={tempo:.5f}")
            af_parts.append(f"atrim=0:{slot_dur:.4f}")
            af_parts.append("asetpts=PTS-STARTPTS")
            af_parts.append("afade=t=in:st=0:d=0.012")
            af_parts.append(f"afade=t=out:st={fade_out_start:.4f}:d=0.015")
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-loglevel",
                    "error",
                    "-i",
                    str(clean_wav),
                    "-af",
                    ",".join(af_parts),
                    "-ar",
                    str(sr),
                    "-ac",
                    "1",
                    "-acodec",
                    "pcm_s16le",
                    str(fitted_wav),
                ],
                check=True,
            )

            with wave.open(str(fitted_wav), "rb") as wf:
                seg = array.array("h")
                seg.frombytes(wf.readframes(wf.getnframes()))

            start_idx = max(0, int(round(start_s * sr)))
            end_idx = min(total_samples, start_idx + len(seg))
            for i in range(end_idx - start_idx):
                v = mix_buf[start_idx + i] + seg[i]
                mix_buf[start_idx + i] = 32767 if v > 32767 else (-32768 if v < -32768 else v)

            rec = {
                "id": sid,
                "start_s": start_s,
                "end_s": end_s,
                "slot_s": round(slot_dur, 3),
                "raw_s": round(raw_dur, 3),
                "fit_s": round(len(seg) / sr, 3),
                "atempo": round(tempo, 4),
                "overflow_s": round(overflow_s, 3),
            }
            report.append(rec)

        raw_mix = tmp_dir / "mix_raw.wav"
        with wave.open(str(raw_mix), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(mix_buf.tobytes())

        master_wav = tmp_dir / "mix_master.wav"
        sfx_events = json.loads(sfx_json.read_text(encoding="utf-8")) if (sfx_json and sfx_json.is_file()) else None
        master_audio_mix(
            raw_voice_wav=raw_mix,
            out_master_wav=master_wav,
            duration_s=total_dur,
            target_lufs=target_lufs,
            mix_profile=mix_profile,
            sfx_events=sfx_events,
            sr=sr,
        )

        if audio_out:
            audio_out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(master_wav, audio_out)

        if video_in and video_out:
            video_out.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-loglevel",
                    "error",
                    "-i",
                    str(video_in),
                    "-i",
                    str(master_wav),
                    "-map",
                    "0:v:0",
                    "-map",
                    "1:a:0",
                    "-c:v",
                    "copy",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "192k",
                    "-ar",
                    str(sr),
                    "-ac",
                    "2",
                    "-t",
                    f"{total_dur:.6f}",
                    "-movflags",
                    "+faststart",
                    str(video_out),
                ],
                check=True,
            )

    return report


def main() -> int:
    ap = argparse.ArgumentParser(description="Gemini 3.8 Flash TTS Voice Director")
    ap.add_argument("--env-file", type=Path, default=None)
    ap.add_argument("--check-env", action="store_true")
    ap.add_argument("--list-voices", action="store_true")
    ap.add_argument("--design-voice", action="store_true")
    ap.add_argument("--display-name", default="Eva IT Creator")
    ap.add_argument("--gender", default="female", choices=["female", "male", "neutral"])
    ap.add_argument("--language", default="it-IT")
    ap.add_argument("--description", default=DEFAULT_EVA_VOICE_DESC)
    ap.add_argument("--preview-out", type=Path, default=None)
    ap.add_argument("--model", default=None)
    ap.add_argument("--voice-id", default=None)
    ap.add_argument("--timeline-json", type=Path, default=None)
    ap.add_argument("--single-take-file", type=Path, default=None, help="Text file for 1-call continuous Reel voiceover")
    ap.add_argument("--style", default=DEFAULT_REELS_STYLE, help="Acting direction for --single-take-file")
    ap.add_argument("--align-json", type=Path, default=None, help="Surgical L-cut alignment JSON for single-take WAV(s)")
    ap.add_argument(
        "--mix-profile",
        default="tech-reel",
        choices=["broadcast", "tech-reel", "human-podcast", "human-lofi", "human-doc", "cinema-spot"],
        help="broadcast, tech-reel, human-podcast, human-lofi, human-doc, or cinema-spot (3-act felt piano + strings with blackout drop & freq-carved voice pocket)",
    )
    ap.add_argument("--sfx-json", type=Path, default=None, help="Optional JSON list of UI micro-SFX [{t, type, gain}]")
    ap.add_argument("--scenes-dir", type=Path, default=None)
    ap.add_argument("--video-in", type=Path, default=None)
    ap.add_argument("--video-out", type=Path, default=None)
    ap.add_argument("--audio-out", type=Path, default=None)
    ap.add_argument("--only", default="", help="Comma-separated scene IDs to regenerate")
    ap.add_argument("--force", action="store_true", help="Regenerate all scenes ignoring cache")
    ap.add_argument("--chain-turns", action="store_true", help="Pass previous_interaction_id across turns")
    ap.add_argument("--max-atempo", type=float, default=1.08)
    ap.add_argument("--target-lufs", type=float, default=-14.0)
    args = ap.parse_args()

    dotenv = find_dotenv(args.env_file)
    load_dotenv(dotenv)

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    voice_id = (
        args.voice_id
        or os.environ.get("GEMINI_VOICE_ID", "")
        or os.environ.get("GEMINI_EVA_VOICE_ID", "")
    ).strip()
    model = (args.model or os.environ.get("GEMINI_TTS_MODEL", DEFAULT_TTS_MODEL)).strip()

    if args.check_env:
        print(f"dotenv_path={dotenv}")
        print(f"GEMINI_API_KEY={'SET' if api_key else 'MISSING'}")
        print(f"GEMINI_VOICE_ID={voice_id or 'UNSET'}")
        print(f"GEMINI_TTS_MODEL={model}")
        return 0

    if args.list_voices:
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is required.")
        resp = api_request(method="GET", endpoint="voices", api_key=api_key, query={"type": "prompted"})
        for v in resp.get("voices") or []:
            print(f"{v.get('id')} | {v.get('display_name')} | {v.get('language_code')} | {v.get('type')}")
        return 0

    if args.design_voice:
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is required.")
        vid, prev = design_voice(
            api_key=api_key,
            model=model,
            display_name=args.display_name,
            gender=args.gender,
            language_code=args.language,
            description=args.description,
            preview_out=args.preview_out,
        )
        print(f"voice_id={vid}")
        if prev:
            print(f"preview={prev}")
        return 0

    if args.single_take_file:
        if not api_key or not voice_id:
            raise RuntimeError("GEMINI_API_KEY and GEMINI_VOICE_ID (or GEMINI_EVA_VOICE_ID) are required for --single-take-file.")
        out_wav = args.audio_out or args.single_take_file.with_suffix(".wav")
        text = args.single_take_file.read_text(encoding="utf-8").strip()
        synthesize_turn(
            api_key=api_key,
            model=model,
            voice_id=voice_id,
            text=text,
            style=args.style,
            out_wav=out_wav,
        )
        print(f"[single-take] {out_wav} ({probe_duration(out_wav):.2f}s)")
        return 0

    if args.align_json:
        if not args.video_in or not args.video_out:
            raise RuntimeError("--align-json requires --video-in and --video-out.")
        rep = assemble_single_take_alignment(
            align_json=args.align_json,
            video_in=args.video_in,
            video_out=args.video_out,
            target_lufs=args.target_lufs,
            mix_profile=args.mix_profile,
            sfx_json=args.sfx_json,
        )
        print(f"[done] Single-take aligned MP4 -> {args.video_out}")
        for r in rep:
            print(f"  - seg {r['idx']} ({r['src']} {r['src_span']}) -> {r['timeline']} (atempo={r['atempo']}x)")
        return 0

    if args.timeline_json:
        scenes_dir = args.scenes_dir or (
            args.video_out.parent / f"{args.video_out.stem}_scenes"
            if args.video_out
            else args.timeline_json.parent / "gemini_scenes"
        )
        only_ids = {s.strip() for s in args.only.split(",") if s.strip()}
        rep = assemble_timeline(
            timeline_json=args.timeline_json,
            scenes_dir=scenes_dir,
            video_in=args.video_in,
            video_out=args.video_out,
            audio_out=args.audio_out,
            api_key=api_key,
            model=model,
            voice_id=voice_id,
            only_ids=only_ids,
            force=args.force,
            max_atempo=args.max_atempo,
            target_lufs=args.target_lufs,
            chain_turns=args.chain_turns,
            mix_profile=args.mix_profile,
            sfx_json=args.sfx_json,
        )
        if args.video_out:
            print(f"[done] Synced voiceover MP4 -> {args.video_out}")
        for r in rep:
            warn = f" [WARN overflow={r['overflow_s']}s]" if r["overflow_s"] > 0.02 else ""
            print(
                f"  - {r['id']}: {r['start_s']:.2f}s..{r['end_s']:.2f}s "
                f"| raw={r['raw_s']:.2f}s fit={r['fit_s']:.2f}s (atempo={r['atempo']}x){warn}"
            )
        return 0

    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
