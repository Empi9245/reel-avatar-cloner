---
name: reel-avatar-cloner
description: >-
  Universal AI filmmaking, viral Reel/TikTok cloning, high-budget commercial direction, and custom avatar video studio
  (supports any custom character plus built-in @Eva demo). Activates for ANY request involving setup/onboarding for video
  production, cloning a reference video 1:1 with an avatar, AI video/commercial creation, Reels/TikToks, screenwriting,
  production design, costume/prop continuity, storyboards, Google Flow (gflow), Nano Banana, Veo 3.1, Omni 1.2 Flash,
  Higgsfield / Seedance 2.5 / Kling / Arcads workflows, de-slop photorealism, eye/face/hand fixes, Italian voiceover
  (gemini-3.8-flash-tts / ElevenLabs / recorded / local), Remotion 3D PIP compositing, zero-halo LaMa cleaning, or viral
  montage (IT or EN). Do not use for pure backend/frontend software engineering unrelated to video, film, visual media,
  or avatar production.
metadata:
  version: 5.1.0
  license: MIT
---

# Reel Avatar Cloner & Universal AI Video Studio (v5.1)

Portable multi-character, multi-provider AI video studio for **1:1 cloning viral Reels/TikToks** and producing **high-budget AI commercials, talking-head UGC Reels, and motion-graphics spots** with **any custom avatar** (`./characters/<slug>/`) or the built-in **`@Eva` demo cast**.

---

## Phase 0 — First-Run Setup Doctor, Provider Check, Character & Format Menu (MANDATORY FIRST)

Whenever starting in a **new workspace**, when the user asks how to use/set up the skill, or when no `.reel-studio-profile.json` exists yet in the workspace:

1. **Audit Dependencies & Motion Skills First (Zero Guesswork):**
   - Run `python <skill_dir>/scripts/check_setup.py --json` immediately.
   - If required tools (`python >= 3.10`, `ffmpeg`/`ffprobe`, `cv2`/`numpy`/`PIL`) or format-needed runtimes (`node >= 18` for Remotion, `uv`, `yt-dlp`, `onnxruntime` for LaMa cleaning, `rembg` for 3D alpha PIP) are **MISSING**, present the exact OS-matched install commands from [references/onboarding-and-formats.md](./references/onboarding-and-formats.md) (`winget` / `brew` / `apt` / `pip install -r <skill_dir>/requirements.txt`), install/verify what the user approves, and re-run `check_setup.py --json` before proceeding.
   - Also inspect `companion_skills` in the JSON report: whenever building **Remotion**, **HyperFrames**, or **motion-graphics** scenes (Formats #1/#2/#3/#4), verify/install missing packs from [`references/onboarding-and-formats.md §1b`](./references/onboarding-and-formats.md) (`remotion-dev/skills` incl. `remotion-elements`, `heygen-com/hyperframes`, `Remocn/remocn`, `Tejashmakwana/motionmaxxing`, `greensock/gsap-skills`, `LottieFiles/motion-design-skill`, or run `python <skill_dir>/scripts/check_setup.py --print-motion-install`).
2. **Connect Video, Photo & Voice Providers:**
   - **Video:** Check `gflow` status/credits (`check_setup.py` probes `gflow credits list`). If not logged in or user prefers another route, ask what they want to use: **Google Flow (`gflow-cli` — recommended free/pro)**, **Gemini API (`GEMINI_API_KEY`)**, **External Web Generators** (Higgsfield/Seedance 2.5, Kling, Runway, Sora via prompt pack), **Own Footage / Screen Recordings**, **Remotion-only (`$0`)**, or an optional **Local GPU** setup.
   - **Photos/Keyframes:** Confirm **Google Flow (`nano-2.1`)**, **Gemini Image API**, external tools (**Midjourney / Flux / Ideogram / ChatGPT Image**), **User's real photos**, or local GPU.
   - **Voice/Audio:** Confirm **Gemini 3.8 Flash TTS** (`GEMINI_API_KEY` + `GEMINI_VOICE_ID` / `--design-voice`), **ElevenLabs**, **User's recorded voice**, **Mute (`-an`) for native TikTok sound**, or optional local TTS.
3. **Select or Create Character / Avatar:**
   - Ask who the protagonist is:
     - **Custom person / colleague / brand avatar:** Run `python <skill_dir>/scripts/check_setup.py --init-character "<Name>"`, ask for **1–3 photos** in `characters/<slug>/photos/` (plus optional clean 10–30s voice sample in `voice/`), or generate a fresh AI `Cast Kit v1`.
     - **Built-in Demo (`@Eva`):** Immediately ready from `resources/` (`eva_canonical_warm_armadio.png`, `eva_voice_master.wav`, etc.).
     - **Faceless / Voiceover-Only:** No character photos needed.
   - Save the user's choices via `check_setup.py --save-profile` into `.reel-studio-profile.json`.
4. **Present the 5 Video Production Formats:**
   - Present the **5 Formats** from [references/onboarding-and-formats.md](./references/onboarding-and-formats.md) and ask which one to proceed with *(if the user already provided a reference video or named a format, finish Steps 0.1–0.3 concisely and route right into it!)*:
     1. **1:1 Viral Video Cloner** — *"Carica/passami un video di riferimento e lo rifaccio identico col tuo personaggio"*
     2. **High-Budget Cinema Commercial / Trap-Style Viral Spot** — multi-scene AI spot with grounded props, FACS acting, SFX & seamless loop
     3. **Talking-Head UGC / Creator Tech Reel** — handheld creator delivery + Remotion 3D alpha pop-out cards
     4. **Voiceover-Only Motion Graphics / Screen Demo** — `$0` AI video credits + natural `1.00x` Italian VO & UI SFX
     5. **New Avatar & Voice Cast Kit Studio** — create a reusable identity-locked character & voice pack

---

## Mandatory Research-First & Continuous Learning Law

1. **Zero Blind Retries After Errors or Visual Defects:** Before prompting—and whenever any CLI error (`WAF exit 10`, `exit 11`, `exit 27`, `status 4`, `PROMINENT_PEOPLE`) or visual review (`read_file`) shows bad eyes, unwanted smiles, wrong era props, stiff framing, or crew mismatch—**STOP retrying blindly**. Consult the reference bibles below and search **GitHub, Reddit (`r/VEO3`, `r/GoogleFlow`, `r/GeminiAI`, `r/aifilmmaking`), Notion, X, and YouTube**.
2. **Real Photos Ground Real Props:** Never ask AI to invent real hardware/locations from memory. Fetch clean **Wikimedia Commons** photos, inspect via `read_file`, and supply `max 2–3` references.
3. **Always Persist New Learnings:** Log verified fixes to [references/community-playbooks-and-learnings.md](./references/community-playbooks-and-learnings.md).

---

## References Router (Load On Demand — One Level Deep)

| Reference Bible | Load Immediately When Working On |
|---|---|
| [references/onboarding-and-formats.md](./references/onboarding-and-formats.md) | **Phase 0 First-Run Onboarding, Dependency Installers (Win/Mac/Linux), Provider Matrix, Multi-Character Setup & 5 Formats** |
| [references/motion-graphics-remotion-and-hyperframes.md](./references/motion-graphics-remotion-and-hyperframes.md) | **Remotion (`remotion-elements`, `Remocn`) & HyperFrames (`motion-doctrine`, `cut-the-curve`, `motionmaxxing`, `GSAP`) Anti-Slop Craft & QA** |
| [references/hollywood-commercial-production-bible.md](./references/hollywood-commercial-production-bible.md) | **Screenwriting, Treatment, Production Design, Costume, Props, Color Script, Ad Strategy** (`4-Part Viral Arc`, `6-axis scorer`) |
| [references/de-slop-and-photorealism-masterclass.md](./references/de-slop-and-photorealism-masterclass.md) | **Killing "AI Slop", Keyframes, Character/Prop Sheets, FACS Acting, Eye/Hand Symmetry & Dual QA Gates** |
| [references/shot-director-and-video-engines.md](./references/shot-director-and-video-engines.md) | **Video Prompting, Camera/FOV°, Seedance 2.5, Genjutsu, `gflow` `veo-lite`/`omni-1.2-flash`, Take Triage & Error Fixes** |
| [references/community-playbooks-and-learnings.md](./references/community-playbooks-and-learnings.md) | **Living Production Memory (`§1–§14`):** `1.00x` anti-2x VO cadence, `Linear` `-13.8 LUFS` audio depth, multi-angle grillz & loop polish |
| [references/voice-and-character-reference.md](./references/voice-and-character-reference.md) | **5-Phase Cast Kit & Voice Consistency:** 3-panel headless sheet, phonetic pangram + ElevenLabs v4 tags, `Shot Caller v2` split-screen |
| [references/flow-prompts-and-safety.md](./references/flow-prompts-and-safety.md) | **Google Flow Banned Tokens & Eye Gaze Locks:** `assert_flow_safe` lexicon, Head-Lead Rule, Single-Target Gaze Lock |
| [references/artistic-direction-and-realism.md](./references/artistic-direction-and-realism.md) | **1:1 Talking-Head Cloning & 3D Pop-Out PIP:** 5-Block UGC architecture, female/talent hand choreography, Remotion `<OffthreadVideo>` |
| [references/multi-clip-consistency-and-local-h3.md](./references/multi-clip-consistency-and-local-h3.md) | **Single-Face Multi-Room Law, `gflow-cli`, Gemini API Omni/Veo & Optional Local GPU Ref2VA** |
| [references/zero-halo-text-removal.md](./references/zero-halo-text-removal.md) | **Neural B-Roll Cleaning (`LaMa FP32` + `4-DOF`):** erasing source captions/logos cleanly with zero halo |
| [references/voiceover-and-audio-mix.md](./references/voiceover-and-audio-mix.md) | **Natural `1.00x` Italian Single-Take VO & Mix:** `gemini-3.8-flash-tts`, chest warmth, surgical cuts, `-14 LUFS` linear master |
| [references/viral-halo-and-free-analytics.md](./references/viral-halo-and-free-analytics.md) | **70/30 Viral Halo Growth:** `$0` outlier mining (`yt-dlp`), IG Trial Reels benchmarks (`<20%` skip, `>1%` sends) |
| [references/audio-and-sound-matching.md](./references/audio-and-sound-matching.md) | **TikTok Mute-First Audio & Mashup Finder:** `read_file` listening + Shazam (`--tempo-sweep`) + Scissors cueing |
| [references/cta-and-dm-funnel.md](./references/cta-and-dm-funnel.md) | **Platform Conversion Funnels:** IG (`commenta "promo"`) vs TikTok (`scrivimi "promo" in DM`) split templates |

Eval scenarios live in [evals/evals.json](./evals/evals.json).

---

## The 8-Stage Production Pipeline

1. **Premise & Script (`hollywood-commercial-production-bible.md §2`):** Build the **4-Part Viral Arc** (`Hook on Peak -> Context -> Escalation -> Seamless Loop/Cliffhanger`), score `>= 24/30`, score spoken Italian via `python scripts/viral_preflight.py` (`>= 85/100`) and `ig-human` (`0` AI tells).
2. **Treatment, Production Design & Color Script:** Era-accurate sets, tactile props, wardrobe locks, asymmetric/Dutch framing (ban centered passport-photo framing!).
3. **Real Photos & Character/Prop Sheets (`de-slop-and-photorealism-masterclass.md §2–3`):** Ground real props with **Wikimedia Commons** photos (`max 2–3 --ref`). Use **either** the selected custom character's photos/Cast Kit (`characters/<slug>/`) **or** bundled `@Eva` assets (`resources/`), following `assert_flow_safe` + zero banned AI-slop boosters (`4K|8K|stunning|perfect|masterpiece|crisp`).
4. **Golden Keyframes & Gate #1:** Generate `9:16` stills (`nano-2.1` or user's chosen image tool) naming camera hardware, `>= 3` imperfections, FACS muscle cues, and eye alignment. Inspect `v*_keyframes_sheet.jpg` + `v*_faces_2x_audit.jpg` via `read_file` BEFORE video generation.
5. **Motion Prompting & Video Engine Routing (`shot-director-and-video-engines.md`):**
   - **High-Budget / Multi-Person / Eye-Critical (`gflow`):** `gflow video i2v --model veo-lite` (`720x1280`; ALWAYS omit `--resolution` & `--duration`).
   - **Start->End Interpolation (FLF):** `veo-lite --end-frame` or `omni-1.2-flash --resolution 720p --duration 4..8`.
   - **Solo Talking-Head / Budget Flow:** `omni-1.2-flash --resolution 360p --duration 4..10`.
   - **External / Prompt-Pack Engines:** Output complete `Seedance 2.5` 17-block / `Kling` / `Runway` prompts, import user renders into `work/clips/`.
   - **Safety Guard:** `assert_flow_safe`, serial CLI calls, `20s` cooldown between videos (`5s` images), zero retry on WAF `exit=10`.
6. **Gate #2 — Dense Raw Strip Audit & Frame-Accurate Trim:** Inspect a dense multi-frame strip of every raw clip via `read_file` to trim away early blinks/glare (`ffmpeg -i raw.mp4 -ss <t0> -t <dur> ...`) at clean `1.0x` real time.
7. **Master Assembly, Optics & Deep `1.00x` Audio:** Apply unified 35mm LUT + halation + superellipse film gate, velocity-matched seams, Frame-0 hook, right-safe captions (`x=489`), **strictly `1.00x` zero-stretch dialogue** (ZERO `<short pause>` tags inside sentences, `210–240ms` inter-sentence breaths, `-48 dBFS` warm room tone, set foley ducked `-17..-28 dB`, two-pass `Linear` `-13.8 LUFS` master), and seamless loop closer.
8. **Final Audit & Knowledge Persist:** Verify `(1)` grid (`read_file`), `(2)` `ffprobe` (`1080x1920`, `30fps`, `aac 48kHz stereo`, exact A/V sync, workspace = Downloads), `(3)` **`0 [TOO LOUD]` per-second RMS + `Linear` `loudnorm`**, `(4)` **end-to-end MP4 + tail audio playback via `read_file`**, and append new learnings to `community-playbooks-and-learnings.md`.

---

## Core Bundled Tooling (`scripts/`)

- `check_setup.py`: **Cross-platform Setup Doctor** (`--json`, `--print-motion-install`, `--init-character "<Name>"`, `--save-profile`) checking Python, FFmpeg, Node.js, `uv`, `gflow`, `yt-dlp`, `onnxruntime`, `rembg`, providers, companion motion skills & characters.
- `reel_cloner.py`: `analyze`, `split`, `clean` (`Carve LaMa FP32` + `lama_hybrid`), `caption`, `assemble`, `find-audio`, `swap-hook`.
- `gflow_batch_ingest.py`: `check`, `trim --adaptive-loudnorm`, `grade --gamma 1.10`, `gen-room-anchor`, `pick-anchor`, `match-audio`, `popout-pip`.
- `neural_popout_pip.py`: `rembg u2net_human_seg` ONNX -> `VP9 yuva420p` transparent `.webm` for Remotion `<OffthreadVideo transparent />`.
- `commercial_assemble.py`: Diegetic foley mixer & audio J/L-cut sanitizer.
- `gemini_voice_director.py`: `--design-voice`, `--single-take-file`, `--align-json`, 6 mix profiles (`broadcast`, `tech-reel`, `human-podcast`, `human-lofi`, `human-doc`, `cinema-spot`). Supports `GEMINI_VOICE_ID` (and `GEMINI_EVA_VOICE_ID`).
- `elevenlabs_voice_ref.py`: `--clone-voice`, `--build-golden-sample`, `--unify-dir` STS, `--expressive-tts`.
- `find_viral_outliers.py` & `viral_preflight.py`: `yt-dlp` outlier scanner & `0–100` viral pre-flight scorer.
- `gemini_veo_video.py` & `unsloth_h3_video.py`: Gemini API Veo & optional local MiniMax-H3 Ref2VA CLI bridges.

### Companion Skills Router (When Installed in Workspace)
Combine smoothly with [`remotion-elements`](../remotion-elements/SKILL.md), [`remocn`](../remocn/SKILL.md), [`motionmaxxing`](../motionmaxxing/SKILL.md), [`motion-design`](../motion-design/SKILL.md), [`gsap-core`](../gsap-core/SKILL.md), [`gsap-timeline`](../gsap-timeline/SKILL.md), [`gsap-plugins`](../gsap-plugins/SKILL.md), [`reverse-any-video`](../reverse-any-video/SKILL.md), [`motion-doctrine`](../motion-doctrine/SKILL.md), [`cut-the-curve`](../cut-the-curve/SKILL.md), [`seam-craft`](../seam-craft/SKILL.md), [`oversized-cursor`](../oversized-cursor/SKILL.md), [`captions-overlay`](../captions-overlay/SKILL.md), [`remotion-captions`](../remotion-captions/SKILL.md), [`remotion-markup`](../remotion-markup/SKILL.md), [`ig-reel`](../ig-reel/SKILL.md), [`ig-human`](../ig-human/SKILL.md), and [`tiktok-script`](../tiktok-script/SKILL.md).
