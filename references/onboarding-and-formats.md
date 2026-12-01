# Onboarding, Dependency Setup, Provider Routing & 5-Format Production Menu

Use this guide during **Phase 0** on any new user workspace, or whenever a teammate runs `reel-avatar-cloner` for the first time after installing from GitHub.

---

## 1. Automated Setup Doctor (`scripts/check_setup.py`)

Always run the zero-dependency doctor script FIRST (`Python stdlib` only):

```bash
python <skill_dir>/scripts/check_setup.py
# Or structured JSON for automated checks:
python <skill_dir>/scripts/check_setup.py --json
```

### What It Audits & Exact OS Install Commands

| Dependency | Needed For | Windows (`winget` / `pip`) | macOS (`brew` / `pip3`) | Linux (`apt` / `pip3`) |
|---|---|---|---|---|
| **Python >= 3.10** | All pipeline scripts | `winget install Python.Python.3.13` | `brew install python@3.13` | `sudo apt-get install -y python3 python3-pip` |
| **FFmpeg + FFprobe** | Audio mastering (`loudnorm`, `sidechaincompress`), video trims & muxing | `winget install Gyan.FFmpeg` | `brew install ffmpeg` | `sudo apt-get install -y ffmpeg` |
| **Core Python libs** | Frame inspection, LUT optics, kinetic captions (`cv2`, `numpy`, `pillow`) | `pip install -r <skill_dir>/requirements.txt` | `pip3 install -r <skill_dir>/requirements.txt` | `pip3 install -r <skill_dir>/requirements.txt` |
| **Node.js >= 18 + npm** | Remotion 3D pop-out PIP & motion graphics | `winget install OpenJS.NodeJS.LTS` | `brew install node@20` | `sudo apt-get install -y nodejs npm` |
| **uv** | Installing `gflow-cli` & running isolated Python 3.12 `rembg` | `powershell -c "irm https://astral.sh/uv/install.ps1 \| iex"` | `brew install uv` | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| **Google Flow CLI (`gflow`)** | Automated free/subscription Flow stills (`nano-2.1`) & video (`veo-lite`, `omni-1.2-flash`) | `uv tool install gflow-cli && gflow auth login --browser chrome` | `uv tool install gflow-cli && gflow auth login --browser chrome` | `uv tool install gflow-cli && gflow auth login --browser chrome` |
| **yt-dlp** *(optional)* | Format #1 URL downloads & outlier channel mining (`find_viral_outliers.py`) | `pip install -U yt-dlp` | `brew install yt-dlp` | `pip3 install -U yt-dlp` |
| **onnxruntime** *(optional)* | Zero-halo Carve LaMa FP32 text/logo cleaning | `pip install onnxruntime-directml` *(or `onnxruntime`)* | `pip3 install onnxruntime` | `pip3 install onnxruntime` |
| **rembg** *(optional)* | True-alpha VP9 3D pop-out PIP (`neural_popout_pip.py`) | Auto-runs isolated via `uv run --python 3.12 --with rembg ...` | Auto-runs isolated via `uv run --python 3.12 --with rembg ...` | Auto-runs isolated via `uv run --python 3.12 --with rembg ...` |

> **Important Note on Browser Login (`gflow auth login`):** Always have the human user run `gflow auth login --browser chrome` in their **visible interactive terminal** so Chrome opens on their desktop. Afterwards verify with `gflow credits list`.

### 1b. Companion Motion, Remotion & HyperFrames Skills (Recommended Power-Ups)

For broadcast-grade motion graphics, kinetic typography, Remotion 3D cards, and HTML/GSAP renders, pair `reel-avatar-cloner` with these verified open-source skills (automatically audited by `check_setup.py --json`):

| Companion Pack | License | Why Install It | Exact Install Command |
|---|---|---|---|
| **Official Remotion Skills** (`remotion-dev/skills`, incl. `remotion-elements`, `remotion-captions`, `remotion-markup`, `remotion-render`) | Official | API correctness, clamped `interpolate`/`spring`, `<OffthreadVideo>`, Elements registry (`v4.0.548+`) | `npx --yes skills add remotion-dev/skills --skill "*" -y --copy` |
| **Official HyperFrames Skills** (`heygen-com/hyperframes`, incl. `hyperframes`, `hyperframes-registry`, `reverse-any-video`) | Apache-2.0 | Deterministic HTML/CSS/GSAP video rendering, ~450 blocks, Figma & frame-accurate video remakes | `npx --yes skills add heygen-com/hyperframes --skill "*" -y --copy` |
| **Remocn** (`Remocn/remocn`) | MIT | "shadcn/ui for Remotion": **935 MIT components**, live catalog `remocn.dev/llms-components.txt`, hosted MCP `remocn.dev/mcp` | `npx --yes skills add Remocn/remocn --skill remocn -y --copy` |
| **MotionMaxxing** (`Tejashmakwana/motionmaxxing`) | Apache-2.0 | Anti-slop curves built from **4,288 measured pro moves**, `slop.md`, G0–G5 render QA gates for HyperFrames/HTML+GSAP | `npx --yes skills add Tejashmakwana/motionmaxxing --skill motionmaxxing -y --copy` |
| **GSAP Official Skills** (`greensock/gsap-skills`) | MIT | Seek-safe `gsap.timeline()`, core tweens, `SplitText`, `Flip`, and easing plugins | `npx --yes skills add greensock/gsap-skills --skill gsap-core --skill gsap-timeline --skill gsap-plugins -y --copy` |
| **LottieFiles Motion Design** (`LottieFiles/motion-design-skill`) | MIT | Universal timing tables, Disney principles, entrance/exit choreography across all engines | `npx --yes skills add LottieFiles/motion-design-skill --skill motion-design -y --copy` |

Print missing commands anytime via: `python <skill_dir>/scripts/check_setup.py --print-motion-install`.

---

## 2. Multi-Provider Routing (Video, Photos, Voice)

Never force one tool if the user prefers another! During onboarding, detect what is ready and ask how they want to generate **Video**, **Photos**, and **Voice**:

### A. Video Generation Providers
1. **Google Flow CLI (`gflow-cli`) — Primary Recommended:** Uses existing Google AI Pro/Ultra/Flow subscription web credits (`$0` extra API deposit). Routes `veo-lite` (`720p`) for multi-person/eye-critical/high-budget scenes and `omni-1.2-flash` for solo talking heads / FLF interpolation.
2. **Gemini API (`GEMINI_API_KEY` — `gemini-omni-1.2-flash` / `Veo`):** Official API via `gemini-omni-flash-api` or `scripts/gemini_veo_video.py` (uses AI Studio billing/Developer credits).
3. **External Web AI Generators (Prompt Pack + Import):** User pastes our `MCSLA` / `17-Block Shot Director` prompts into **Higgsfield / Seedance 2.5**, **Kling**, **Runway**, or **Sora**, downloads `.mp4` clips into `work/clips/`, and our pipeline handles trim, grading, optics, audio master, and assembly automatically.
4. **Own Footage / Screen Recordings / Motion Graphics (`$0` credits):** User provides smartphone clips or screen demos; Remotion + FFmpeg build the entire Reel.
5. **Optional Local GPU (`Unsloth Studio` / `sd-cli`):** Offline MiniMax-H3 Ref2VA / HyperFlow / Wan 2.2 (`scripts/unsloth_h3_video.py`, run 1 heavy job at a time).

### B. Photo / Keyframe Providers
1. **Google Flow (`nano-2.1` / `nano2`) — Primary Free Choice:** Best character consistency with `--ref` photos (`max 2–3` refs).
2. **Gemini Image API (`GEMINI_API_KEY`)**
3. **External Web Image Tools (Prompt Pack + Import):** Midjourney, Flux, Ideogram, ChatGPT Image, Higgsfield Soul ID.
4. **User's Own Real Photos** (directly usable for `--ref` identity anchoring).
5. **Optional Local GPU** (`Z-Image-Turbo`, `FLUX.3 Klein`).

### C. Voice / Audio Providers
1. **Gemini 3.8 Flash TTS (`scripts/gemini_voice_director.py`) — Free Tier Default:** Persistent 1-year Voice Design (`GEMINI_VOICE_ID`), 1 continuous Single-Take call per video (`10 RPD` free tier), zero speed-stretch (`1.00x`).
2. **ElevenLabs (`scripts/elevenlabs_voice_ref.py` — Optional Paid Starter+):** Instant Voice Cloning (`--clone-voice`) + Speech-to-Speech timbre lock across multi-clip takes (`--unify-dir`).
3. **User's Real Recorded Voice (`WAV` / `MP3`):** Directly cleaned, EQ'd, and mastered to `-13.8..-14.0 LUFS` broadcast specs.
4. **Mute for Native TikTok / Reels Trending Sound (`-an` or Voice + SFX only, ZERO music):** Paired with `audio-and-sound-matching.md` sound discovery & Scissors cueing.
5. **Optional Local GPU TTS** (`VoxCPM2` 48 kHz Design/Clone / `Qwen3-TTS`).

Save the user's choices cleanly into `.reel-studio-profile.json`:
```bash
python <skill_dir>/scripts/check_setup.py --workdir . --save-profile \
  --video-provider google_flow --image-provider google_flow \
  --voice-provider gemini_tts --character <slug> --character-dir ./characters/<slug>
```

---

## 3. Custom Character & Avatar System (Use Any Person or Built-In `@Eva`)

Every workflow adapts dynamically to the selected talent:

1. **Use Your Own Person / Brand Influencer (`./characters/<slug>/`):**
   - Initialize the folder cleanly:
     ```bash
     python <skill_dir>/scripts/check_setup.py --workdir . --init-character "Marco"
     ```
   - User drops **1–3 sharp reference photos** into `./characters/<slug>/photos/` (ideally clear frontal portrait + 3/4 view + wardrobe) and an optional **10–30s clean voice sample** into `./characters/<slug>/voice/`.
   - Always describe the character cleanly using visual attributes + Flow-safe handle (no celebrity/filtered names).
2. **Create a Brand-New AI Avatar (`Cast Kit v1`):**
   - Follow [`references/voice-and-character-reference.md`](./voice-and-character-reference.md): generate a 3-panel headless gray turnaround sheet + design a matching voice via `gemini_voice_director.py --design-voice` -> saved into `./characters/<slug>/`.
3. **Built-In Ready Demo (`@Eva`):**
   - Stored in `<skill_dir>/resources/` (`eva_canonical_warm_armadio.png`, `eva_studio_navy_anchor.jpg`, `eva_con_tshirt.png`, `eva_front_single.png`, `eva_turnaround_1.jpg`, `eva_voice_master.wav`). Great for instant first-run tests!
4. **Faceless / Voiceover-Only:** No avatar photos needed.

---

## 4. The 5 Video Production Formats (Present Clearly to the User)

When onboarding or asked *"what can we make?"*, present these **5 concrete formats** and ask which one they want to start with:

| # | Format Name | What It Does & When to Pick It | Key Tools Used |
|---|---|---|---|
| **1** | **1:1 Viral Video Cloner** *(Carica un video -> lo rifaccio identico col tuo personaggio)* | Pass an `.mp4` or TikTok/IG link: we analyze every cut (`sheet_orig.jpg`), swap in your chosen character (matching outfit, camera angle, framing & actions), scrub/clean source text & logos with zero-halo `LaMa`, translate/rewrite punchy natural Italian captions & VO, and rebuild the full video. | `reel_cloner.py` + FFmpeg + chosen Video/Voice provider + optional `onnxruntime` (`LaMa`) & Remotion (`Node`) |
| **2** | **High-Budget Cinema Commercial / Trap-Style Viral Spot** | Build an original multi-scene cinematic ad or micro-drama (`20–30s`, `8–14` kinetic cuts, custom sets, Wikimedia-grounded real props, FACS acting, velocity-matched transitions, seamless grammatical + visual loop, broadcast VO+SFX). | `hollywood-commercial-production-bible.md` + `de-slop-and-photorealism-masterclass.md` + `veo-lite` / Seedance + FFmpeg |
| **3** | **Talking-Head UGC / Creator Tech Reel (w/ 3D Pop-Out Cards)** | Natural handheld creator commentary with your character's head/shoulders popping out in true 3D alpha (`VP9 .webm`) over animated UI cards, hook swaps, and `human-podcast` close-mic mastering. | `gflow_batch_ingest.py` + `neural_popout_pip.py` (`uv` + `rembg`) + Remotion (`Node`) |
| **4** | **Voiceover-Only Motion Graphics / Screen Demo (`$0` AI Video Credits)** | Turn screen recordings, website tours, or Remotion animations into high-retention Italian promos with causal storytelling, single-take `1.00x` VO, and sculpted UI SFX at `-13.8 LUFS`. | Remotion (`Node`) / screen capture + `gemini_voice_director.py` + `commercial_assemble.py` |
| **5** | **New Avatar & Voice Cast Kit Studio** | Design a reusable, studio-locked digital creator from scratch (or onboard a real colleague/client from 1–3 selfies + voice sample) into `./characters/<slug>/` ready for unlimited episodes. | `check_setup.py --init-character` + `voice-and-character-reference.md` + `gemini_voice_director.py --design-voice` |
