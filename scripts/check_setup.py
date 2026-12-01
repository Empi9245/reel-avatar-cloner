#!/usr/bin/env python3
"""Cross-platform dependency, provider, companion motion skill, and character setup doctor for reel-avatar-cloner (v5.1.0).

Uses Python standard library ONLY so it runs safely on a fresh machine before pip packages are installed.

Subcommands / Modes:
  python check_setup.py                   Human-readable setup audit & install instructions
  python check_setup.py --json            Machine-readable JSON report for AI agents
  python check_setup.py --print-motion-install
                                          Print install commands for missing Remotion/HyperFrames/Motion skills
  python check_setup.py --init-character "Marco"
                                          Create ./characters/marco/{photos,voice,cast_kit} + character.json
  python check_setup.py --save-profile --video-provider google_flow --image-provider google_flow \
    --voice-provider gemini_tts --character marco --character-dir ./characters/marco
                                          Save .reel-studio-profile.json in --workdir
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

SKILL_DIR = Path(__file__).resolve().parent.parent


def detect_os() -> str:
    sys_name = platform.system().lower()
    if sys_name.startswith("win"):
        return "windows"
    if sys_name == "darwin":
        return "macos"
    return "linux"


def load_env_values(workdir: Path) -> dict[str, str]:
    vals: dict[str, str] = {}
    candidates: list[Path] = []
    for base in (workdir, Path.cwd(), SKILL_DIR):
        for cand in (base, *base.parents):
            env_f = cand / ".env"
            if env_f.is_file() and env_f not in candidates:
                candidates.append(env_f)
    # Lowest precedence first so closer .env overrides parent .env
    for env_f in reversed(candidates):
        try:
            for raw in env_f.read_text(encoding="utf-8", errors="ignore").splitlines():
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                vals[k.strip()] = v.strip().strip('"').strip("'")
        except OSError:
            pass
    for k, v in os.environ.items():
        if v:
            vals[k] = v
    return vals


def run_cmd_quick(args: list[str], timeout: int = 6) -> tuple[int, str, str]:
    try:
        res = subprocess.run(args, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
        return res.returncode, res.stdout or "", res.stderr or ""
    except (OSError, subprocess.TimeoutExpired) as exc:
        return -1, "", str(exc)


def parse_version_tuple(text: str) -> tuple[int, ...] | None:
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text)
    if not m:
        return None
    return tuple(int(x) for x in m.groups() if x is not None)


def find_gflow_bin() -> str | None:
    found = shutil.which("gflow")
    if found:
        return found
    uv_bin = Path.home() / ".local" / "bin" / ("gflow.exe" if os.name == "nt" else "gflow")
    if uv_bin.is_file():
        return str(uv_bin)
    return None


def probe_gflow(gflow_bin: str | None) -> dict[str, Any]:
    if not gflow_bin:
        return {
            "status": "not_installed",
            "bin": None,
            "credits_summary": None,
            "note": "Install with: uv tool install gflow-cli && gflow auth login --browser chrome",
        }
    env = os.environ.copy()
    env.setdefault("GFLOW_CLI_UPDATE_CHECK", "0")
    try:
        res = subprocess.run(
            [gflow_bin, "credits", "list"],
            capture_output=True, text=True, timeout=15, env=env, encoding="utf-8", errors="replace"
        )
        rc, out, err = res.returncode, res.stdout or "", res.stderr or ""
    except (OSError, subprocess.TimeoutExpired) as exc:
        rc, out, err = -1, "", str(exc)

    combined = (out + "\n" + err).strip()
    if rc == 0 and combined:
        m_tot = re.search(r"Total credits:\s*([0-9.,]+)", combined, re.IGNORECASE)
        lines = [ln.strip() for ln in combined.splitlines() if ln.strip() and not set(ln.strip()) <= set("┌─┬┐│├┼┤└┴┘ ")]
        summary = f"Total credits: {m_tot.group(1)}" if m_tot else " | ".join(lines[:4])
        return {
            "status": "ready",
            "bin": gflow_bin,
            "credits_summary": summary,
        }
    return {
        "status": "needs_login",
        "bin": gflow_bin,
        "credits_summary": None,
        "detail": combined[:240],
        "note": "Run: gflow auth login --browser chrome",
    }


def probe_ffmpeg_caps(ffmpeg_bin: str | None) -> dict[str, Any]:
    if not ffmpeg_bin:
        return {"installed": False, "filters": {}, "encoders": {}}
    _, out_f, _ = run_cmd_quick([ffmpeg_bin, "-hide_banner", "-filters"], timeout=6)
    _, out_e, _ = run_cmd_quick([ffmpeg_bin, "-hide_banner", "-encoders"], timeout=6)
    filters = {
        "loudnorm": "loudnorm" in out_f,
        "sidechaincompress": "sidechaincompress" in out_f,
        "rubberband": "rubberband" in out_f,
    }
    encoders = {
        "libx264": "libx264" in out_e,
        "aac": bool(re.search(r"\baac\b", out_e)),
        "libvpx_vp9": "libvpx-vp9" in out_e,
    }
    return {"installed": True, "path": ffmpeg_bin, "filters": filters, "encoders": encoders}


def check_local_gpu(env_vals: dict[str, str]) -> dict[str, Any]:
    sd_cli = shutil.which("sd-cli")
    if not sd_cli:
        cand = Path.home() / ".unsloth" / "stable-diffusion.cpp" / ("sd-cli.exe" if os.name == "nt" else "sd-cli")
        if cand.is_file():
            sd_cli = str(cand)
    studio_reachable = False
    try:
        with urllib.request.urlopen("http://127.0.0.1:8888/api/system", timeout=1) as resp:
            studio_reachable = resp.status == 200
    except (urllib.error.URLError, TimeoutError, OSError):
        pass
    hf_hub = env_vals.get("UNSLOTH_HF_HUB") or env_vals.get("HF_HUB_CACHE") or ""
    ready = bool(sd_cli) or studio_reachable
    return {
        "status": "ready" if ready else "not_detected",
        "sd_cli": sd_cli,
        "unsloth_studio_api": studio_reachable,
        "hf_hub_env": hf_hub or None,
    }


def install_hint(tool: str, os_name: str) -> str:
    hints: dict[str, dict[str, str]] = {
        "ffmpeg": {
            "windows": "winget install Gyan.FFmpeg",
            "macos": "brew install ffmpeg",
            "linux": "sudo apt-get update && sudo apt-get install -y ffmpeg",
        },
        "node": {
            "windows": "winget install OpenJS.NodeJS.LTS",
            "macos": "brew install node@20",
            "linux": "sudo apt-get install -y nodejs npm",
        },
        "uv": {
            "windows": 'powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"',
            "macos": "brew install uv",
            "linux": "curl -LsSf https://astral.sh/uv/install.sh | sh",
        },
        "gflow": {
            "windows": "uv tool install gflow-cli && gflow auth login --browser chrome",
            "macos": "uv tool install gflow-cli && gflow auth login --browser chrome",
            "linux": "uv tool install gflow-cli && gflow auth login --browser chrome",
        },
        "yt-dlp": {
            "windows": "pip install -U yt-dlp  (or: winget install yt-dlp.yt-dlp)",
            "macos": "brew install yt-dlp  (or: pip install -U yt-dlp)",
            "linux": "pip install -U yt-dlp",
        },
        "python_core": {
            "windows": f'pip install -r "{SKILL_DIR / "requirements.txt"}"',
            "macos": f'pip3 install -r "{SKILL_DIR / "requirements.txt"}"',
            "linux": f'pip3 install -r "{SKILL_DIR / "requirements.txt"}"',
        },
        "onnxruntime": {
            "windows": "pip install onnxruntime-directml  (or: pip install onnxruntime)",
            "macos": "pip3 install onnxruntime",
            "linux": "pip3 install onnxruntime",
        },
        "rembg": {
            "windows": "uv run --python 3.12 --with rembg --with onnxruntime ...  (auto-isolated) or pip install rembg",
            "macos": "uv run --python 3.12 --with rembg --with onnxruntime ...  or pip3 install rembg",
            "linux": "uv run --python 3.12 --with rembg --with onnxruntime ...  or pip3 install rembg",
        },
    }
    return hints.get(tool, {}).get(os_name, "")


def detect_characters(workdir: Path) -> dict[str, Any]:
    profile_path = workdir / ".reel-studio-profile.json"
    saved_profile = None
    if profile_path.is_file():
        try:
            saved_profile = json.loads(profile_path.read_text(encoding="utf-8"))
        except Exception:
            saved_profile = {"error": "Invalid JSON in .reel-studio-profile.json"}

    custom_chars: list[dict[str, Any]] = []
    for base_dir in (workdir / "characters", SKILL_DIR / "characters"):
        if base_dir.is_dir():
            for d in sorted(p for p in base_dir.iterdir() if p.is_dir()):
                photos = sorted(
                    str(f.name)
                    for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp")
                    for f in (d / "photos" if (d / "photos").is_dir() else d).glob(ext)
                )
                voices = sorted(
                    str(f.name)
                    for ext in ("*.wav", "*.mp3", "*.m4a")
                    for f in (d / "voice" if (d / "voice").is_dir() else d).glob(ext)
                )
                custom_chars.append({
                    "slug": d.name,
                    "path": str(d),
                    "has_config": (d / "character.json").is_file(),
                    "photos_count": len(photos),
                    "voice_samples_count": len(voices),
                })

    eva_res = SKILL_DIR / "resources"
    eva_ready = (eva_res / "eva_canonical_warm_armadio.png").is_file() and (eva_res / "eva_voice_master.wav").is_file()
    return {
        "saved_profile_path": str(profile_path) if profile_path.is_file() else None,
        "saved_profile": saved_profile,
        "custom_characters": custom_chars,
        "demo_character": {
            "name": "@Eva",
            "available": eva_ready,
            "resources_dir": str(eva_res),
        },
    }


def _extract_skill_version(skill_md: Path) -> str | None:
    try:
        head = skill_md.read_text(encoding="utf-8", errors="ignore").splitlines()[:25]
    except OSError:
        return None
    for line in head:
        m = re.match(r"^\s*version:\s*[\"']?([^\"'\s]+)", line)
        if m:
            return m.group(1)
    return None


def detect_companion_skills(workdir: Path) -> dict[str, Any]:
    raw_roots = [
        SKILL_DIR.parent,
        workdir / ".agents" / "skills",
        workdir / ".claude" / "skills",
        Path.home() / ".agents" / "skills",
        Path.home() / ".claude" / "skills",
    ]
    roots: list[Path] = []
    seen_roots: set[str] = set()
    for r in raw_roots:
        try:
            key = str(r.resolve())
        except OSError:
            key = str(r)
        if key not in seen_roots and r.is_dir():
            seen_roots.add(key)
            roots.append(r)

    packs = [
        (
            "remotion_skills",
            "Remotion Official Skills (incl. remotion-elements)",
            ["remotion-best-practices", "remotion-elements"],
            'npx --yes skills add remotion-dev/skills --skill "*" -y --copy',
        ),
        (
            "hyperframes_skills",
            "HyperFrames Official Skills (HTML/GSAP video + registry)",
            ["hyperframes", "hyperframes-registry"],
            'npx --yes skills add heygen-com/hyperframes --skill "*" -y --copy',
        ),
        (
            "remocn",
            "Remocn Component Skill (935 MIT Remotion primitives)",
            ["remocn"],
            "npx --yes skills add Remocn/remocn --skill remocn -y --copy",
        ),
        (
            "motionmaxxing",
            "MotionMaxxing (4,288 measured moves & G0-G5 anti-slop QA)",
            ["motionmaxxing"],
            "npx --yes skills add Tejashmakwana/motionmaxxing --skill motionmaxxing -y --copy",
        ),
        (
            "gsap_skills",
            "GSAP Official Skills (core, timeline, plugins)",
            ["gsap-core", "gsap-timeline", "gsap-plugins"],
            "npx --yes skills add greensock/gsap-skills --skill gsap-core --skill gsap-timeline --skill gsap-plugins -y --copy",
        ),
        (
            "motion_design",
            "LottieFiles Universal Motion Design Principles",
            ["motion-design"],
            "npx --yes skills add LottieFiles/motion-design-skill --skill motion-design -y --copy",
        ),
    ]

    results: dict[str, Any] = {}
    for key, label, required_dirs, install_cmd in packs:
        found: dict[str, str] = {}
        versions: dict[str, str] = {}
        for req_name in required_dirs:
            for root in roots:
                skill_md = root / req_name / "SKILL.md"
                if skill_md.is_file():
                    found[req_name] = str(skill_md.parent)
                    ver = _extract_skill_version(skill_md)
                    if ver:
                        versions[req_name] = ver
                    break
        missing_parts = [n for n in required_dirs if n not in found]
        results[key] = {
            "label": label,
            "installed": len(missing_parts) == 0,
            "present": sorted(found.keys()),
            "missing": missing_parts,
            "versions": versions,
            "install": install_cmd,
        }
    return results


def run_audit(workdir: Path) -> dict[str, Any]:
    os_name = detect_os()
    env_vals = load_env_values(workdir)

    py_ver = tuple(sys.version_info[:3])
    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")
    ff_caps = probe_ffmpeg_caps(ffmpeg_bin)

    node_bin = shutil.which("node")
    node_ver = None
    if node_bin:
        rc, out, _ = run_cmd_quick([node_bin, "--version"])
        if rc == 0:
            node_ver = out.strip()
    node_tuple = parse_version_tuple(node_ver or "")

    npm_bin = shutil.which("npm")
    npx_bin = shutil.which("npx")
    uv_bin = shutil.which("uv")
    ytdlp_bin = shutil.which("yt-dlp")

    py_pkgs = {
        pkg: (importlib.util.find_spec(pkg) is not None)
        for pkg in ("cv2", "numpy", "PIL", "onnxruntime", "rembg")
    }

    gflow_info = probe_gflow(find_gflow_bin())
    gemini_key_set = bool(env_vals.get("GEMINI_API_KEY") and not env_vals["GEMINI_API_KEY"].startswith("your_"))
    gemini_voice_id = env_vals.get("GEMINI_VOICE_ID") or env_vals.get("GEMINI_EVA_VOICE_ID") or ""
    if gemini_voice_id.startswith("your_"):
        gemini_voice_id = ""
    eleven_key_set = bool(env_vals.get("ELEVENLABS_API_KEY") and not env_vals["ELEVENLABS_API_KEY"].startswith("your_"))
    local_gpu = check_local_gpu(env_vals)

    cli = {
        "python": {"installed": True, "ok": py_ver >= (3, 10, 0), "version": f"{py_ver[0]}.{py_ver[1]}.{py_ver[2]}", "path": sys.executable},
        "ffmpeg": {"installed": bool(ffmpeg_bin), "ok": bool(ffmpeg_bin), **ff_caps},
        "ffprobe": {"installed": bool(ffprobe_bin), "ok": bool(ffprobe_bin), "path": ffprobe_bin},
        "node": {
            "installed": bool(node_bin),
            "ok": bool(node_tuple and node_tuple[0] >= 18),
            "version": node_ver,
            "path": node_bin,
            "purpose": "Required for Remotion 3D PIP / motion-graphics renders",
        },
        "npm": {"installed": bool(npm_bin), "path": npm_bin},
        "npx": {"installed": bool(npx_bin), "path": npx_bin},
        "uv": {"installed": bool(uv_bin), "path": uv_bin, "purpose": "Recommended for gflow-cli & isolated Python 3.12 rembg"},
        "yt_dlp": {"installed": bool(ytdlp_bin), "path": ytdlp_bin, "purpose": "Optional for outlier channel scanning & reference downloads"},
    }

    missing_required: list[dict[str, str]] = []
    if not cli["python"]["ok"]:
        missing_required.append({"item": "python>=3.10", "install": "Install Python 3.10+ from https://www.python.org/downloads/"})
    if not cli["ffmpeg"]["installed"] or not cli["ffprobe"]["installed"]:
        missing_required.append({"item": "ffmpeg + ffprobe", "install": install_hint("ffmpeg", os_name)})
    core_py_missing = [k for k in ("cv2", "numpy", "PIL") if not py_pkgs[k]]
    if core_py_missing:
        missing_required.append({"item": f"Python core packages ({', '.join(core_py_missing)})", "install": install_hint("python_core", os_name)})

    companion_skills = detect_companion_skills(workdir)

    missing_optional: list[dict[str, str]] = []
    if not cli["node"]["ok"]:
        missing_optional.append({"item": "node>=18 (for Remotion)", "install": install_hint("node", os_name)})
    if not cli["uv"]["installed"]:
        missing_optional.append({"item": "uv", "install": install_hint("uv", os_name)})
    if gflow_info["status"] != "ready":
        missing_optional.append({"item": f"gflow-cli ({gflow_info['status']})", "install": install_hint("gflow", os_name)})
    if not cli["yt_dlp"]["installed"]:
        missing_optional.append({"item": "yt-dlp", "install": install_hint("yt-dlp", os_name)})
    if not py_pkgs["onnxruntime"]:
        missing_optional.append({"item": "onnxruntime (for zero-halo LaMa cleaning)", "install": install_hint("onnxruntime", os_name)})
    if not py_pkgs["rembg"]:
        missing_optional.append({"item": "rembg (for 3D alpha pop-out PIP)", "install": install_hint("rembg", os_name)})
    for pack in companion_skills.values():
        if not pack["installed"]:
            missing_optional.append({"item": f"skill: {pack['label']}", "install": pack["install"]})

    providers = {
        "video": {
            "google_flow_cli": gflow_info,
            "gemini_veo_api": {"status": "ready" if gemini_key_set else "needs_api_key", "key_env": "GEMINI_API_KEY"},
            "external_web_tools": {
                "status": "available_manual_prompt_pack",
                "options": ["Higgsfield / Seedance 2.5", "Kling", "Runway", "Sora", "Custom footage / screen recording"],
            },
            "local_gpu": local_gpu,
        },
        "image": {
            "google_flow_nano21": gflow_info,
            "gemini_api": {"status": "ready" if gemini_key_set else "needs_api_key"},
            "external_web_tools": {
                "status": "available_manual_prompt_pack",
                "options": ["Midjourney", "Flux / Ideogram", "ChatGPT Image", "User reference photos"],
            },
            "local_gpu": local_gpu,
        },
        "voice": {
            "gemini_3_8_flash_tts": {
                "status": "ready" if (gemini_key_set and gemini_voice_id) else ("needs_voice_design" if gemini_key_set else "needs_api_key"),
                "api_key_set": gemini_key_set,
                "voice_id_set": bool(gemini_voice_id),
                "env_vars": ["GEMINI_API_KEY", "GEMINI_VOICE_ID (or GEMINI_EVA_VOICE_ID)"],
            },
            "elevenlabs": {"status": "ready" if eleven_key_set else "not_configured", "env_var": "ELEVENLABS_API_KEY"},
            "local_or_recorded": {"status": "available", "options": ["User recorded WAV/MP3", "Local GPU TTS", "Mute for native TikTok sound"]},
        },
    }

    formats = [
        {"id": 1, "name": "1:1 Viral Video Cloner", "pitch": "Upload/pass a reference Reel/TikTok and rebuild it with your own character"},
        {"id": 2, "name": "High-Budget Cinema Commercial / Trap-Style Viral Spot", "pitch": "Multi-scene AI commercial / short drama with custom sets, props, SFX & seamless loop"},
        {"id": 3, "name": "Talking-Head UGC / Creator Tech Reel", "pitch": "Fast-paced smartphone creator video with Remotion 3D pop-out cards & hook swaps"},
        {"id": 4, "name": "Voiceover-Only Motion Graphics / Screen Demo", "pitch": "Remotion/screen-recording promo with Italian single-take VO & SFX ($0 video credits)"},
        {"id": 5, "name": "New Avatar & Voice Cast Kit Studio", "pitch": "Create a reusable, identity-locked character sheet & cloned voice from 1-3 photos"},
    ]

    return {
        "skill_version": "5.1.0",
        "os": os_name,
        "workdir": str(workdir),
        "skill_dir": str(SKILL_DIR),
        "core_ready": len(missing_required) == 0,
        "cli": cli,
        "python_packages": py_pkgs,
        "providers": providers,
        "characters": detect_characters(workdir),
        "companion_skills": companion_skills,
        "missing_required": missing_required,
        "missing_optional": missing_optional,
        "formats": formats,
    }


def init_character(workdir: Path, name: str) -> Path:
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-") or "custom-avatar"
    cdir = workdir / "characters" / slug
    for sub in ("photos", "voice", "cast_kit"):
        (cdir / sub).mkdir(parents=True, exist_ok=True)
    cfg = cdir / "character.json"
    if not cfg.exists():
        cfg.write_text(
            json.dumps(
                {
                    "name": name.strip(),
                    "slug": slug,
                    "language": "it-IT",
                    "prompt_handle": f"@{slug}",
                    "notes": "Drop 1-3 clear reference photos into ./photos/ and optional 10-30s clean voice WAV/MP3 into ./voice/.",
                    "gemini_voice_id": "",
                    "elevenlabs_voice_id": "",
                    "preferred_wardrobe": "",
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
    return cdir


def save_profile(args: argparse.Namespace, workdir: Path) -> Path:
    prof_path = workdir / ".reel-studio-profile.json"
    existing: dict[str, Any] = {}
    if prof_path.is_file():
        try:
            existing = json.loads(prof_path.read_text(encoding="utf-8"))
        except Exception:
            existing = {}
    if args.video_provider:
        existing["video_provider"] = args.video_provider
    if args.image_provider:
        existing["image_provider"] = args.image_provider
    if args.voice_provider:
        existing["voice_provider"] = args.voice_provider
    if args.character:
        existing["character"] = args.character
    if args.character_dir:
        existing["character_dir"] = args.character_dir
    existing["skill_version"] = "5.1.0"
    prof_path.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")
    return prof_path


def print_human(report: dict[str, Any]) -> None:
    print(f"=== reel-avatar-cloner Setup Doctor (v{report['skill_version']} | OS: {report['os']}) ===")
    print(f"Workdir  : {report['workdir']}")
    print(f"Skill dir: {report['skill_dir']}\n")

    print("[1] Core CLI & Runtime:")
    for k, info in report["cli"].items():
        status = "OK" if info.get("installed") else "MISSING"
        extra = info.get("version") or info.get("path") or info.get("purpose") or ""
        print(f"  - {k:8s}: {status:7s} {extra}")
    ff = report["cli"]["ffmpeg"]
    if ff.get("installed"):
        print(f"    filters={ff['filters']} | encoders={ff['encoders']}")

    print("\n[2] Python Packages:")
    for pkg, ok in report["python_packages"].items():
        print(f"  - {pkg:14s}: {'OK' if ok else 'MISSING'}")

    print("\n[3] Media Providers:")
    gf = report["providers"]["video"]["google_flow_cli"]
    print(f"  - Video | Google Flow CLI : {gf['status']}" + (f" ({gf['credits_summary']})" if gf.get("credits_summary") else ""))
    print(f"  - Video | Gemini Veo API  : {report['providers']['video']['gemini_veo_api']['status']}")
    print(f"  - Video | External Web    : {', '.join(report['providers']['video']['external_web_tools']['options'])}")
    print(f"  - Video | Local GPU       : {report['providers']['video']['local_gpu']['status']}")
    tts = report["providers"]["voice"]["gemini_3_8_flash_tts"]
    print(f"  - Voice | Gemini 3.8 TTS  : {tts['status']} (api_key={tts['api_key_set']}, voice_id={tts['voice_id_set']})")
    print(f"  - Voice | ElevenLabs      : {report['providers']['voice']['elevenlabs']['status']}")

    print("\n[4] Characters:")
    chars = report["characters"]
    print(f"  - Saved profile : {chars['saved_profile_path'] or 'none (first run)'}")
    print(f"  - Built-in demo : @Eva ({'ready' if chars['demo_character']['available'] else 'missing assets'})")
    if chars["custom_characters"]:
        for c in chars["custom_characters"]:
            print(f"  - Custom avatar : {c['slug']} ({c['photos_count']} photos, {c['voice_samples_count']} voice files) -> {c['path']}")
    else:
        print("  - Custom avatar : none yet (run --init-character \"<Name>\" to create one)")

    print("\n[4b] Companion Motion / Remotion / HyperFrames Skills:")
    for sk in report["companion_skills"].values():
        if sk["installed"]:
            ver_txt = ", ".join(f"{k}={v}" for k, v in sk["versions"].items())
            print(f"  - {sk['label']:54s}: OK" + (f" ({ver_txt})" if ver_txt else ""))
        else:
            print(f"  - {sk['label']:54s}: MISSING -> {sk['install']}")

    if report["missing_required"]:
        print("\n[!] MISSING REQUIRED DEPENDENCIES (Install First):")
        for m in report["missing_required"]:
            print(f"  * {m['item']} -> {m['install']}")
    else:
        print("\n[OK] All core dependencies are installed.")

    if report["missing_optional"]:
        print("\n[i] Optional / Feature-Specific Dependencies:")
        for m in report["missing_optional"]:
            print(f"  * {m['item']} -> {m['install']}")

    print("\n[5] Available Video Formats:")
    for f in report["formats"]:
        print(f"  {f['id']}. {f['name']} — {f['pitch']}")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Check dependencies, providers & characters for reel-avatar-cloner.")
    ap.add_argument("--workdir", default=".", help="Project working directory (defaults to CWD).")
    ap.add_argument("--json", action="store_true", help="Output structured JSON.")
    ap.add_argument("--print-motion-install", action="store_true", help="Print copy-paste install commands for missing Remotion/HyperFrames/Motion skills.")
    ap.add_argument("--init-character", default="", help="Initialize ./characters/<slug>/ template folder.")
    ap.add_argument("--save-profile", action="store_true", help="Save .reel-studio-profile.json in --workdir.")
    ap.add_argument("--video-provider", default="")
    ap.add_argument("--image-provider", default="")
    ap.add_argument("--voice-provider", default="")
    ap.add_argument("--character", default="")
    ap.add_argument("--character-dir", default="")
    args = ap.parse_args()

    workdir = Path(args.workdir).resolve()
    workdir.mkdir(parents=True, exist_ok=True)

    did_action = False
    if args.init_character:
        cdir = init_character(workdir, args.init_character)
        if args.json:
            print(json.dumps({"initialized_character_dir": str(cdir), "config": str(cdir / "character.json")}, indent=2))
        else:
            print(f"Initialized custom character folder: {cdir}")
            print(f"1. Put 1-3 photos in: {cdir / 'photos'}")
            print(f"2. Put optional voice WAV/MP3 in: {cdir / 'voice'}")
            print(f"3. Edit metadata if needed: {cdir / 'character.json'}")
        did_action = True

    if args.save_profile:
        prof = save_profile(args, workdir)
        if args.json:
            print(json.dumps({"saved_profile": str(prof), "data": json.loads(prof.read_text(encoding="utf-8"))}, indent=2))
        else:
            print(f"Saved studio profile: {prof}")
        did_action = True

    if did_action:
        return

    if args.print_motion_install:
        skills = detect_companion_skills(workdir)
        missing = [s for s in skills.values() if not s["installed"]]
        if not missing:
            print("# All 6 recommended Remotion/HyperFrames/Motion companion skill packs are already installed.")
        else:
            print("# Install missing Remotion / HyperFrames / Motion companion skills:")
            for s in missing:
                print(s["install"])
        return

    report = run_audit(workdir)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print_human(report)


if __name__ == "__main__":
    main()
