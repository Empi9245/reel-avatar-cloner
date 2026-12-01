# Reel Avatar Cloner (`v5.1.0`) — Universal AI Video & Avatar Studio

An open-source, production-tested AI agent skill for **cloning viral Reels/TikToks 1:1 with any custom character** and directing **high-budget AI commercials, UGC creator Reels, motion-graphics demos, and custom avatar Cast Kits** — across Windows, macOS, and Linux.

Includes a **zero-dependency Setup Doctor** (`scripts/check_setup.py`) that automatically checks tools (FFmpeg, Node.js for Remotion, Python packages, Google Flow `gflow-cli`, Gemini API, `yt-dlp`), audits **companion Motion/Remotion/HyperFrames skills**, guides missing installations, lets the user pick their **Video / Photo / Voice providers** + **Custom Character** (or test immediately with the bundled **`@Eva` demo cast**), and presents **5 ready-to-run video production formats**.

---

## What It Can Make (5 Production Formats)

| # | Format | Ideal For | Highlights |
|---|---|---|---|
| **1** | **1:1 Viral Video Cloner** | *"Upload / send me a reference video and rebuild it identically with my character!"* | Frame-exact cut analysis (`analyze`), identity-matched character replacement, zero-halo `LaMa FP32` text/logo cleaning, Italian caption/VO adaptation & native TikTok audio cues |
| **2** | **High-Budget Cinema Commercial / Trap-Style Spot** | Multi-scene ads, dramatic hooks & micro-dramas (`20–30s`) | Treatment & color script, Wikimedia-grounded real props, FACS muscle acting, velocity-matched zoom seams, seamless loop closer & `-13.8 LUFS` linear VO+SFX mix |
| **3** | **Talking-Head UGC / Creator Tech Reel** | Smartphone-style creator commentary + animated cards | Remotion `<OffthreadVideo transparent />` 3D alpha pop-out PIP (`VP9`), 5-block anti-AI acting, close-mic voice warmth (`human-podcast`) |
| **4** | **Voiceover-Only Motion Graphics / Screen Demo** | Software launches, app walkthroughs & `$0` AI video-credit promos | Natural `1.00x` Italian single-take storytelling (`gemini-3.8-flash-tts`), sculpted UI SFX, kinetic captions & Remotion renders |
| **5** | **New Avatar & Voice Cast Kit Studio** | Creating a permanent digital creator or onboarding a real colleague/client | Builds `./characters/<name>/` from 1–3 photos (or generates a fresh 3-panel headless turnaround sheet) + persistent custom voice |

---

## Quickstart for Colleagues & Team Members (3 Steps)

### 1. Install the Skill into Your AI Coding Agent

Compatible with **Antigravity**, **Claude Code**, **Codex**, **Cursor**, **Windsurf**, and **Gemini CLI**:

- **Option A — Skills CLI (Recommended):**
  ```bash
  npx skills add Empi9245/reel-avatar-cloner
  ```
- **Option B — Direct Git Clone into Your Project Workspace:**
  ```bash
  # For Antigravity / universal .agents discovery:
  git clone https://github.com/Empi9245/reel-avatar-cloner.git .agents/skills/reel-avatar-cloner

  # Or for Claude Code (.claude/skills):
  git clone https://github.com/Empi9245/reel-avatar-cloner.git .claude/skills/reel-avatar-cloner
  ```

### 2. Paste This First Prompt to Your AI

Once installed, open your project folder with your AI assistant and send this message (in Italian or English):

> *"Usa la skill `reel-avatar-cloner`: controlla prima tutte le dipendenze del mio PC (`check_setup.py`), aiutami a installare quello che manca, colleghiamo o scegliamo i tool per video, foto e voce, fammi impostare il mio personaggio (o la demo @Eva) e poi mostrami i 5 formati video tra cui scegliere."*

The agent will automatically run `scripts/check_setup.py --json`, guide you through installing anything missing, connect your preferred providers, configure your character in `./characters/<name>/` (or use the bundled `@Eva` demo), and let you pick a format!

### 3. Recommended Companion Motion Pack (Remotion + HyperFrames + Anti-Slop)

For maximum motion-graphics quality in Remotion & HyperFrames projects, also install the verified open-source companion skills (audited automatically by `check_setup.py --print-motion-install`):

```bash
npx --yes skills add remotion-dev/skills --skill "*" -y --copy
npx --yes skills add heygen-com/hyperframes --skill "*" -y --copy
npx --yes skills add Remocn/remocn --skill remocn -y --copy
npx --yes skills add Tejashmakwana/motionmaxxing --skill motionmaxxing -y --copy
npx --yes skills add greensock/gsap-skills --skill gsap-core --skill gsap-timeline --skill gsap-plugins -y --copy
npx --yes skills add LottieFiles/motion-design-skill --skill motion-design -y --copy
```

### 4. Optional Pre-Install Check (Manual Terminal Run)

If you want to inspect your machine yourself before starting:

```bash
python .agents/skills/reel-avatar-cloner/scripts/check_setup.py
python .agents/skills/reel-avatar-cloner/scripts/check_setup.py --print-motion-install
pip install -r .agents/skills/reel-avatar-cloner/requirements.txt
cp .agents/skills/reel-avatar-cloner/.env.example .env
```

---

## Dependencies & Supported Providers

| Category | Options & Notes | Required? |
|---|---|---|
| **Runtime Core** | **Python 3.10+**, **FFmpeg + FFprobe**, `opencv-python-headless`, `numpy`, `pillow` (`requirements.txt`) | **Yes** |
| **Remotion Engine** | **Node.js 18+ + npm** (needed for Formats #1/#3/#4 Remotion renders & 3D pop-out PIP compositions) | For Remotion formats |
| **Neural Helpers** | `uv` + `rembg` (auto-isolated Python 3.12 3D alpha masking), `onnxruntime` (zero-halo LaMa text removal), `yt-dlp` (reference downloads & outlier mining) | Optional per feature |
| **Video Providers** | **Google Flow CLI** (`uv tool install gflow-cli` + `gflow auth login --browser chrome`, uses Flow web credits at `$0` extra API cost), **Gemini API** (`GEMINI_API_KEY`), **Higgsfield / Seedance 2.5 / Kling / Runway / Sora** (prompt packs + import), **Your own footage / screen captures**, or optional **Local GPU** (`unsloth_h3_video.py`) | Pick 1+ |
| **Photo Providers** | **Google Flow (`nano-2.1`)**, **Gemini Image API**, **Midjourney / Flux / Ideogram / ChatGPT Image**, **Your own photos**, or optional **Local GPU** | Pick 1+ |
| **Voice Providers** | **Gemini 3.8 Flash TTS** (free-tier API key from [Google AI Studio](https://aistudio.google.com/apikey)), **ElevenLabs** (optional Starter+ for IVC/STS), **Your own recorded WAV/MP3**, **Mute (`-an`) for native TikTok sound**, or optional **Local TTS** | Pick 1+ |

---

## Using Your Own Character vs. Built-In `@Eva` Demo

- **Your Custom Character (Recommended for Production):**
  ```bash
  python scripts/check_setup.py --init-character "Marco"
  ```
  Drop **1–3 clear photos** into `characters/marco/photos/` and (optionally) a clean 10–30s voice sample into `characters/marco/voice/`.
- **Built-In Demo (`@Eva`):**
  Ready out of the box inside `resources/` (`eva_canonical_warm_armadio.png`, `eva_studio_navy_anchor.jpg`, `eva_con_tshirt.png`, `eva_front_single.png`, `eva_turnaround_1.jpg`, `eva_voice_master.wav`) so any new user can run test shots on Day 1 without uploading personal photos.

---

## Repository Structure

```text
reel-avatar-cloner/
├── SKILL.md                                     # Core agent instructions (Phase 0 onboarding, 8-stage pipeline & router)
├── README.md                                    # Quickstart, 5-format showcase & team installation guide
├── requirements.txt                             # Cross-platform Python core & optional dependencies
├── LICENSE                                      # MIT License
├── .env.example                                 # Credential template (Gemini API, Voice ID, optional ElevenLabs/overrides)
├── .gitignore                                   # Excludes .env, .reel-studio-profile.json, characters/, work/, __pycache__
├── evals/
│   └── evals.json                               # Trigger & workflow regression eval scenarios (v5.0.0)
├── references/
│   ├── onboarding-and-formats.md                # Phase 0 setup doctor guide, OS installers, providers & 5 video formats
│   ├── motion-graphics-remotion-and-hyperframes.md # Remotion/Elements/Remocn + HyperFrames/MotionMaxxing/GSAP anti-slop bible
│   ├── hollywood-commercial-production-bible.md # Screenwriting, treatment, production design, costume/props & color script
│   ├── de-slop-and-photorealism-masterclass.md  # De-slop realism, character sheets, FACS acting & Gate #1 face audits
│   ├── shot-director-and-video-engines.md       # Camera/FOV°, Seedance 2.5 17-block spine, gflow veo-lite & Gate #2 trims
│   ├── community-playbooks-and-learnings.md     # Verified learnings (§1–§14): 1.00x VO cadence, linear -13.8 LUFS, loop rules
│   ├── artistic-direction-and-realism.md        # 5-block UGC prompts, natural hand choreography & Remotion 3D PIP
│   ├── voice-and-character-reference.md         # 5-Phase Cast Kit, Voice Sheet & Shot Caller v2 split-screen pipeline
│   ├── flow-prompts-and-safety.md               # Google Flow banned tokens, Head-Lead rule & eye gaze locks
│   ├── multi-clip-consistency-and-local-h3.md   # Star topology, gflow-cli, Gemini API & optional local GPU examples
│   ├── zero-halo-text-removal.md                # Carve LaMa FP32 + 4-DOF hybrid B-roll text/logo removal
│   ├── voiceover-and-audio-mix.md               # Single-take Italian VO, chest warmth & ducked SFX mixing
│   ├── viral-halo-and-free-analytics.md         # 70/30 Viral Halo strategy, IG/TikTok benchmarks & $0 analytics stack
│   ├── audio-and-sound-matching.md              # Mute-first TikTok audio discovery, Shazam offsets & Scissors cues
│   └── cta-and-dm-funnel.md                     # Instagram vs TikTok conversion funnels & LinkDM templates
├── resources/
│   ├── eva_canonical_warm_armadio.png           # Built-in @Eva demo anchor (warm daylight UGC)
│   ├── eva_studio_navy_anchor.jpg               # Built-in @Eva demo studio anchor
│   ├── eva_con_tshirt.png                       # Built-in @Eva demo neutral studio portrait
│   ├── eva_front_single.png                     # Built-in @Eva demo frontal portrait
│   ├── eva_turnaround_1.jpg                     # Built-in @Eva demo turnaround sheet
│   ├── eva_voice_master.wav                     # Built-in @Eva demo 34s master voice sample
│   └── emoji_*.png                              # High-DPI iOS emoji PNGs for caption pills
└── scripts/
    ├── check_setup.py                           # Stdlib-only OS dependency, provider & character setup doctor
    ├── reel_cloner.py                           # Reference video analyzer, scene splitter, LaMa cleaner & assembler
    ├── gflow_batch_ingest.py                    # Flow CLI check, adaptive trim, LAB/gamma grading, anchors & VP9 PIP
    ├── neural_popout_pip.py                     # Isolated rembg u2net_human_seg true-alpha VP9 3D pop-out PIP
    ├── commercial_assemble.py                   # Commercial diegetic foley mixer & J/L-cut sanitizer
    ├── gemini_voice_director.py                 # Gemini 3.8 Flash TTS Voice Design, single-take & broadcast audio mix
    ├── elevenlabs_voice_ref.py                  # Optional ElevenLabs IVC cloning, request stitching & STS unification
    ├── find_viral_outliers.py                   # yt-dlp channel-median outlier scanner (views / median >= 2.5x)
    ├── viral_preflight.py                       # Free local "Grow Now" script scorer (0–100, halo & promo modes)
    ├── gemini_veo_video.py                      # Direct Gemini API Veo video bridge
    └── unsloth_h3_video.py                      # Optional local Unsloth / sd-cli MiniMax-H3 Ref2VA bridge
```

---

## Quick CLI Reference

```bash
# 1. First-run setup doctor (checks FFmpeg, Node.js, Python libs, gflow, Gemini API & characters)
python scripts/check_setup.py

# 2. Initialize a custom character workspace (drop 1-3 photos + optional voice sample inside)
python scripts/check_setup.py --init-character "Marco"

# 3. Design a custom Gemini 3.8 Italian/English voice once & test preview audio
python scripts/gemini_voice_director.py --design-voice --display-name "Marco IT" --language it-IT --preview-out marco_preview.wav

# 4. Clone a reference Reel (analyze cuts, build storyboard, clean B-roll with LaMa, swap character)
python scripts/reel_cloner.py analyze reference.mp4 --workdir ./work

# 5. Export true-alpha VP9 3D pop-out PIP for Remotion <OffthreadVideo transparent />
uv run --python 3.12 --with rembg --with onnxruntime --with opencv-python-headless --with pillow --with numpy \
  python scripts/neural_popout_pip.py take_01.mp4 --out-dir ./public/pip --crop-y 0.175 --card-top 148
```

---

## License

MIT — see [LICENSE](./LICENSE).
