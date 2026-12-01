# Natural Italian Reels Voiceover & Studio Broadcast Mix (`gemini-3.8-flash-tts`)

Complete, reproducible, zero-cost workflow for adding **lifelike, non-robotic Italian creator voiceovers** and **studio-grade broadcast audio mixing** onto mute motion-graphics / screen-demo Reels (20–30s) using [`scripts/gemini_voice_director.py`](../scripts/gemini_voice_director.py).

---

## 1. Error-Avoidance Matrix (Hard-Won Production Guardrails)

Before running a single API call, follow these proven rules to avoid the traps that waste time, quota, or quality:

| Pitfall / Error Seen in Production | Why It Happens | Mandatory Prevention Rule |
| --- | --- | --- |
| **ElevenLabs Free Tier `HTTP 402`** on Italian Library voices | Free accounts cannot call Voice Library voices via API AND have `can_use_instant_voice_cloning: false`. | Use **`gemini-3.8-flash-tts` Voice Design** (`gemini_voice_director.py`) for voiceover-only Reels on free tier; reserve ElevenLabs IVC/STS for paid Starter+. |
| **Fake TV-commercial / English-accented Italian (`"yuro"`, shouting)** | Using ElevenLabs English premade voices (`Laura`, `Sarah`) + `[excited]` tags on Italian copy. | Never use English premade voices for Italian Reels. Create a native `language_code: "it-IT"` custom voice via Gemini Voice Design. |
| **Misplaced Italian stress (`sèguici`) & flat robotic tone** | Local CPU Chatterbox Multilingual ONNX misplaces Italian tonic stresses and flattens prosody. | Do not use local Chatterbox ONNX for final Italian Reels. Use either **`gemini-3.8-flash-tts`** (`gemini_voice_director.py`), **ElevenLabs**, **your own recorded voice**, OR an **optional local GPU TTS stack** (`VoxCPM2` 48 kHz / `Qwen3-TTS 1.7B` 24 kHz if installed). |
| **Gemini Free Tier `HTTP 429` (`3 RPM` / `10 RPD`)** | Splitting a 20s Reel into 5–6 separate API calls burns 50–60% of the daily Free Tier quota AND resets vocal pitch at every cut. | **ALWAYS generate in ONE continuous Single Take (`--single-take-file`)** — 1 request per video, 10x better prosody continuity, auto `429` retry + auto fallback to `gemini-3.8-flash-lite-tts`. |
| **Disconnected bullet-point copy & English calques** | Translating English phrases literally (*"trova dove rompe"*, *"passa tutto da solo"*, *"la parte folle?"*) or writing isolated scene blurbs without causal flow. | Write **1 continuous causal Italian story** (`Hook + Topic -> Kill Skepticism -> Proof -> Twist -> CTA`) matching masculine/feminine pronouns (`lui/gli/questo`) to on-screen text. |
| **Heavy dead-air inhales / clipped last syllables** | `<short pause>` tags create `0.5–0.9s` breathy silences; hard `atrim` cuts clip final syllables if speech exceeds a slot. | Run `ffmpeg silencedetect` (`-32dB`, `d=0.18`), strip heavy inter-clause inhales, and align phrases via `--align-json` with `0.05–0.35s` L-cuts (`atempo` `1.00–1.14x`). |
| **Sterile "AI vacuum" dry voice** | Raw TTS sitting over `0 dB` digital silence sounds artificial even when the voice is human. | Always master with `--mix-profile tech-reel --sfx-json sfx.json` (broadcast EQ/de-ess/compression + `-27 dBFS` sidechain-ducked dark-tech bed + tactile UI micro-SFX at `-22..-25 dBFS` + `-14.0 LUFS`). |
| **Slightly metallic / robotic Google Flow `omni-1.2-flash 360p` voice** | Flow's built-in audio has mild `3.8–6.2 kHz` AAC/vocoder sheen + sterile digital silence; standard `--mix-profile tech-reel` boosts `+2 dB @ 3.2 kHz` and accentuates it. | Master Flow talking-head Reels with **`--mix-profile human-podcast`**: cuts `3.9 kHz` (`-2.4 dB`) & `6.2 kHz` (`-2.2 dB`), rolls off `> 12.2 kHz`, adds Shure SM7B chest warmth (`+2.4 dB @ 165 Hz`, `+1.0 dB @ 290 Hz`), subtle `13/24 ms` close-mic studio room reflections (`aecho`), `-45 dBFS` bandpassed pink room tone (`110–1600 Hz`), and `-33 dBFS` whisper bed + UI SFX at `-14.0 LUFS`. |
| **Shipping unverified audio** | Relying on CLI exit code `0` misses clipped endings or mispronounced acronyms (`D-M` read as `"di... mhm"`). | **ALWAYS play back every final MP4 via `read_file`** from `00:00` to end before delivering. |

---

## 2. Step-by-Step Reproducible Pipeline

### Step 1 — One-Time Voice Design (`voice_...` persisted for 1 year)
Create a native `it-IT` creator voice once and save its ID in `.env` (`GEMINI_VOICE_ID=voice_...`; `GEMINI_EVA_VOICE_ID` is also supported):

```powershell
python scripts/gemini_voice_director.py --design-voice `
  --display-name "Eva IT Creator" --gender female --language it-IT `
  --preview-out eva_voice_preview.wav
```
Listen to `eva_voice_preview.wav` via `read_file` to confirm warm mid-alto timbre, zero accent bleed, and authentic Italian delivery.

### Step 2 — Measure Exact Visual Cuts & Write One Causal Italian Story
Inspect `video_source.mp4` frames (`frame / fps`) to map exact cut timestamps (e.g. `0.00s`, `1.50s`, `3.20s`, `7.20s`, `11.40s`, `15.20s`).
Write `script_dm_single_take.txt` following the **Italian Tech Reels Copy Law**:
1. **0–3s (Hook + Context):** Name the pain + topic immediately (*"Paghi ancora per programmare con l'AI? Smettila, questo è gratis per sempre."*).
2. **3–7s (Kill Skepticism + Live Proof):** Answer *"se è gratis farà schifo"* while tying directly to the screen (*"E non è un giocattolo: gli dai un bug, lancia venti test da solo finché non lo trova."*).
3. **7–11s (Concrete Payoff):** Close the loop naturally (*"Poi corregge due righe di codice, e in un minuto torna tutto a funzionare."*).
4. **11–15s (Escalation Twist):** Add an unexpected bonus (*"Ma la cosa assurda è che ti crea pure il sito, già online e gratis."*).
5. **15–20s (Zero-Friction CTA):** Match platform (`DM`: *"Vuoi provarlo? Seguici e scrivimi promo in DM, te lo mando subito."* / `IG`: *"Vuoi provarlo? Seguici e scrivi promo qui sotto o in DM, te lo mando subito."*).
6. Separate major beats with `<short pause>` (angle brackets — Gemini 3.8 native pause tag) so `silencedetect` finds clean cut points.

### Step 3 — Generate Single-Take Continuous Performance (Cloud Free OR Optional Local GPU)

- **Option A — Gemini 3.8 Flash TTS (1 API Call, Persistent Designed Voice):**
```powershell
python scripts/gemini_voice_director.py `
  --single-take-file script_dm_single_take.txt `
  --audio-out gemini_single_take/dm_full_take.wav
```
- **Option B — Optional Local 48 kHz GPU TTS (`VoxCPM2` / `Qwen3-TTS`, offline & unlimited):**
If you run a local `audio.cpp` / Unsloth Studio TTS setup (`VoxCPM2` for 48 kHz Voice Design or 5–10s zero-shot Voice Cloning, or `Qwen3-TTS 1.7B` for native 24 kHz Italian), pass its exported `.wav` directly into Step 4!
Both Option A and Option B WAV outputs plug directly into **Step 4 & Step 5** (`silencedetect` -> `gemini_voice_director.py --align-json --mix-profile tech-reel --sfx-json`)!
Default `speech_metadata.style` is pre-tuned for **Italian Tech Reels**: close-mic confident authority, brisk forward-leaning momentum, subtle upward inflection between clauses, slight punch on power words, zero slow sighs, never salesy.

### Step 4 — Detect Clause Pauses & Build `align.json` + `sfx.json`
```powershell
ffmpeg -i gemini_single_take/dm_full_take.wav -af "silencedetect=noise=-32dB:d=0.18" -f null -
```
Map each clean speech clause (skipping heavy inhales) in `align_dm.json`:
```json
[
  {"src": "gemini_single_take/dm_full_take.wav", "src_start": 0.30, "src_end": 2.26, "target_start": 0.00, "atempo": 1.12},
  {"src": "gemini_single_take/dm_full_take.wav", "src_start": 2.67, "src_end": 5.02, "target_start": 1.78, "atempo": 1.14}
]
```
Map subtle tactile UI micro-SFX onto exact visual events in `sfx.json` (supported `type`s: `slash`, `sub_pop`, `ui_click`, `chime`, `glass`, `notif`, `pop`):
```json
[
  {"t": 1.00, "type": "slash",    "gain": 0.055},
  {"t": 1.50, "type": "sub_pop",  "gain": 0.075},
  {"t": 3.20, "type": "ui_click", "gain": 0.050},
  {"t": 7.20, "type": "chime",    "gain": 0.055},
  {"t": 11.40, "type": "glass",   "gain": 0.050},
  {"t": 15.20, "type": "notif",   "gain": 0.065}
]
```

### Step 5 — Studio Broadcast Mix & Dual Export (`-c:v copy`, 48 kHz Stereo AAC 192k, `-14.0 LUFS`)
```powershell
python scripts/gemini_voice_director.py `
  --align-json align_dm.json `
  --mix-profile tech-reel `
  --sfx-json sfx.json `
  --video-in video_source_20s.mp4 `
  --video-out FINAL-REEL-DM.mp4
```

**What `--mix-profile tech-reel` applies automatically (pure `ffmpeg` + stdlib math, zero copyright risk — best for clean Gemini 3.8 TTS / VoxCPM2 voiceovers):**
1. **Broadcast Vocal Chain:** `highpass=85Hz`, `+1.8 dB @ 180Hz` warm body, `-2.2 dB @ 360Hz` mud/boxiness cut, `+2.0 dB @ 3.2kHz` mobile speaker clarity, `-1.8 dB @ 6.8kHz` Italian sibilance de-esser, `+1.2 dB @ 9.5kHz` studio air, `acompressor` (`-18dB`, `2.8:1`, `8ms/110ms`, `+2dB` makeup).
2. **Sidechain-Ducked Dark-Tech Ambient Bed:** Minor-9th low-passed (`<= 780Hz`) warm dark pad + muted 116 BPM pulse at `-27 dBFS`, automatically ducked `-4..-5 dB` via `sidechaincompress` whenever the voice speaks and gently rising during visual CTA holds.
3. **Tactile UI Micro-SFX Layer:** Subtle harmonic pops/clicks/chimes aligned to frame-exact visual beats.
4. **Master Loudness:** EBU R128 `loudnorm=I=-14.0:TP=-1.2:LRA=6`, muxed with `-c:v copy` and `+faststart`.

**What `--mix-profile human-podcast` applies automatically (PRIMARY for Google Flow `omni-1.2-flash` talking-head Reels where voice sounds slightly metallic/synthetic):**
1. **Analog Shure SM7B Humanizer Chain (`VOCAL_HUMAN_PODCAST_CHAIN`):**
   - `highpass=78Hz` + `lowpass=12200Hz` (strips sub-rumble and harsh synthetic vocoder buzz above 12.2 kHz)
   - `+2.4 dB @ 165Hz` & `+1.0 dB @ 290Hz` (natural close-mic podcast chest warmth)
   - `-1.8 dB @ 450Hz` (de-box) + gentle `+1.1 dB @ 2150Hz` (organic speech intelligibility without harshness)
   - `-2.4 dB @ 3900Hz` & `-2.2 dB @ 6200Hz` (surgically eliminates Flow's metallic/robotic digital sheen & Italian sibilance)
   - `aecho=0.90:0.88:13|24:0.055|0.025` (imperceptible close-mic wooden-booth early reflections that erase sterile dry-AI acoustics)
   - `acompressor` (`-19dB`, `2.0:1`, `12ms/140ms`, `+1.8dB` makeup) + `asoftclip=type=tanh:threshold=0.94` (subtle analog warmth)
2. **Organic Studio Room Tone (`-45 dBFS`) + Whisper Bed (`-33 dBFS`):** Bandpassed pink room tone (`110–1600 Hz`) keeps continuous natural air between words so syllables never fall into digital zero-vacuum, paired with a barely audible sidechain-ducked studio pad and crisp UI micro-SFX.
3. **Master Loudness:** EBU R128 `-14.0 LUFS` (`TP=-1.2`, `LRA=7`), muxed at `48 kHz` stereo AAC `192k` (`-c:v copy`).

**What `--mix-profile human-lofi` & `--mix-profile human-doc` apply automatically (PRIMARY ready-to-post masters — solves "empty silence / ad vibe" flagged by video retention audits):**
- **`human-lofi` (Promo / Tech Explainer Reels):** Chains the full `VOCAL_HUMAN_PODCAST_CHAIN` (`SM7B` warmth + de-metallicizer) with a copyright-free **94 BPM Lo-Fi Tech groove** (warm Rhodes Dm9->Bbmaj7->Gm9->A7sus4 chords + muted boom-bap kick/brush snare + swung 8th hi-hat, band-shaped `42–2150 Hz`) at **`~12–14%` perceived level** (`-16.5 dBFS` pre-duck -> sidechain-ducked `3.5:1` cleanly whenever `@Eva` speaks) + UI micro-SFX at `-14.0 LUFS`.
- **`human-doc` (Viral Documentary / Cyber-AI Halo Reels):** Chains `VOCAL_HUMAN_PODCAST_CHAIN` with a **104 BPM Dark Documentary Suspense bed** (Vox/Netflix style: pulsing Cm9 sub-bass + moody stereo synth pad + crisp 16th clockwork ticks + muted heartbeat kick, `36–2400 Hz`) at **`~12–14%` perceived level** sidechain-ducked under voice + UI micro-SFX at `-14.0 LUFS`.

### Baked-In Beat (`12–14%`) vs. Native TikTok / IG Trending Sound (`10%` In-App) — Decision Matrix

| Scenario | Recommended Master File | In-App Audio Setting | Why |
| --- | --- | --- | --- |
| **Ready-to-post everywhere (IG Reels, TikTok Business, YT Shorts, X)** | `human-lofi` or `human-doc` (beat baked in at `12–14%`) | Upload directly (or add a quiet native trending sound at **`1%–2%`** on Creator accounts purely for metadata indexing) | Eliminates empty silence ("ad vibe"), guarantees 100% copyright safety on Business accounts, locks groove to visual cuts |
| **Max TikTok / IG Creator Sound-Page Discovery** | `human-podcast` (`VOICE-ONLY-TIKTOK-SOUND.mp4`, zero rhythmic beat) | Add a rising native trending sound inside TikTok/IG and lower its slider to **`8%–12%`** (`100%` Original Voice) | Avoids two beats clashing while indexing the video on the trending sound's discovery feed |

**Best Native In-App Audio Library Search Terms (when using Voice-Only + 10% native sound):**
- *Tech / Promo Reels:* `"chill lofi coding beat"`, `"lofi tech background"`, `"soft corporate lofi"`, `"aesthetic minimal beat"`
- *Documentary / AI Halo Reels:* `"dark lofi tech background"`, `"investigation lofi"`, `"documentary ambient tension"`, `"true crime chill"`, `"minimalist tech suspense"`

### Step 6 — Mandatory Playback Audit
Play every final MP4 via `read_file` and verify with `ffprobe`:
- Exact duration matching source video (`20.000000s`), `h264 + aac 48000Hz stereo`.
- Zero clipped syllables, zero harsh `"s"` sibilance, bed never masks voice, SFX hit exact visual transitions.
