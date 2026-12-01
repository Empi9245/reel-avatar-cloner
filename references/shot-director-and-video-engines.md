# Shot Director, Seedance 2.5 & Video Engine Playbook

> **Rule #1:** *"Write what the camera can see. Mood words give the video generator nothing to hold on to; every emotion, camera shift, and texture becomes concrete observable physics."* — Maxi Made (`Seedance 2.5 Shot Director`)
>
> **Sources Synthesized:** Maxi Made (`Seedance 2.5 Prompt Writer.md`, `The Full Breakdown - Higgsfield GENJUTSU`, `REALISTIC VOICES USING SEEDANCE 2.5`, `Tesla Roadster`), `smixs/visual-skills` (`veo.md`, `camera-lighting-vocabulary.md`, `fixes-and-skeletons.md`, `universal-rules.md`), `OSideMedia/higgsfield-ai-prompt-skill` (`higgsfield-camera`, `higgsfield-troubleshoot`), `0xhughs/director-skills` (`failure_modes_by_model.md`), `gflow-cli` `v0.105+` live verification docs.

## Table of Contents
1. [The Seedance 2.5 Shot Director Skeleton (Maxi Made)](#1-the-seedance-25-shot-director-skeleton-maxi-made)
2. [Lens FOV Table, Camera Placement & Optical Tricks](#2-lens-fov-table-camera-placement--optical-tricks)
3. [Higgsfield GENJUTSU, Realistic Voices & Commercial Logic](#3-higgsfield-genjutsu-realistic-voices--commercial-logic)
4. [Google Flow (`gflow-cli`), Veo 3.1 & Omni 1.2 Engineering](#4-google-flow-gflow-cli-veo-31--omni-12-engineering)
5. [Take Triage, Stop-Rule Ladder & Symptom Fix Matrix](#5-take-triage-stop-rule-ladder--symptom-fix-matrix)

---

## 1. The Seedance 2.5 Shot Director Skeleton (Maxi Made)

Build multi-shot or complex single-take prompts (for Seedance 2.5, Kling 3.0, or complex Veo briefs) as a **self-contained sealed document** (models remember nothing from prior clips). **Spread style into the content blocks it describes** — NEVER stack a generic style prefix on top:

```text
SCENE CONTEXT        [1–2 sentences: what happens, where, when, spatial map of characters]
ACTIVE REFERENCES    [@tag + concise invariant ("face, outfit 100% matches ref") — tag ONLY what appears!]
LOCATION MAP         [Foreground / midground / background, camera axis, light direction, movement paths]
FIRST FRAME/BLOCKING [Exact frame-0 positions, left/right from CAMERA's POV, gaze, composition]
FORMAT MODE          [Single continuous shot ("does not cut on its own") | CUT 1..N | Timed HARD CUTs]
OPTICS               [Shot size + discrete FOV° per segment + optical character (+ "no drift mid-segment")]
CAMERA               [3RD POSITION PRIORITY: height, distance, 1 primary motivated move, operator sway]
ACTION               [Camera motion & subject motion stated separately at timed precision]
PERFORMANCE          [FACS muscle acting, eye-line, catchlights, breath, pore realism — NO mood labels]
PHYSICS              [Mass, inertia, contact shadows, wind/rain/sparks physics]
LIGHTING             [Source, direction, Kelvin balance (3200K/4000K/5600K), key/fill contrast, haze %]
COLOR GRADE          [Palette as material + light beam + role — omit for naturalistic looks]
WARDROBE             [Fabric weight, creases, scene state]
AUDIO                [Only needed sound / dialogue voice lock / ambient bed]
STYLE                [Technical suffix right before locks: look in words, grain, fps — NO director/gear brands]
POSITIVE LOCKS       [Positive-only guardrails enforcing continuity ("headlights stay lit in every cut")]
```

### Non-Negotiable Writing Rules
- **Write in English, Positive Phrasing Only:** State `"stays upright, feet planted"` instead of `"does not fall backward"`.
- **Measurable Quantities Over Vague Adjectives:** Speeds in `km/h`, atmosphere haze in `%` and `meters` (stepping across shots: `20% -> 40%`), giant scale against human height, left/right strictly from camera's viewpoint.
- **No Director Names or Camera/Film Brands in Video Prompts:** Never cite `"Hype Williams"`, `"Roger Deakins"`, `"MTV"`, `"Sony VX1000"` inside video prompts — describe the **optical effect** (`heavy chrome strobe reflections, 107° wide barrel distortion, 3200K tungsten spill, fine silver halide grain`). Eliminates both style-clip bleed and safety filters (`PROMINENT_PEOPLE`).
- **One Primary Camera Move per 5s Clip:** Layer at most 1 subtle handheld breathing tremor; stacking orbit + crane + dolly zoom creates AI mush.
- **Three-Detail Check per Beat:** Environmental pressure + physical body micro-action + sound/visual motif.

---

## 2. Lens FOV Table, Camera Placement & Optical Tricks

Always think in camera focal length, then anchor video prompts with discrete **FOV degrees** (putting `CAMERA` in **3rd position** right after subject & action so FOV isn't ignored):

| Discrete FOV° | Focal Equivalent | Best Storytelling Purpose |
|---|---|---|
| `180°` | Fisheye | Spherical exaggeration, foreground hand/prop looms huge into lens |
| `107°` | 14–16mm Ultra-Wide | Hype kinetic interiors, dramatic Dutch tilt, corridor speed |
| `84°` | 20–24mm Wide | Dynamic establish, group blocking, snake-cam detail-on-wide |
| `63°` | 28–35mm Observational | Natural handheld documentary, street, phonebooth claustrophobia |
| `47°` | 40–50mm Neutral | True human perspective, sharpest zero-distortion eye symmetry |
| `29°` | 75–85mm Portrait | Emotional compression, soft bokeh separation, dialogue close-ups |
| `18°` | 100–135mm Tight CU | Intense micro-acting, grillz/eye close-up with natural identity lock |
| `12°` / `8°` | 180–400mm Tele | Compressed distance / paparazzi observation (`+ atmospheric dust column`) |

- **Shadow-Side Rule:** Position camera on the shadow side of faces for cinema contrast & depth; flat frontal light looks cheap (except deliberate 2002 direct-flash pop-up digicam beats).
- **Whip-Pan Timing:** Minimum **`0.8s`** travel (`0.3s settled A -> 0.8s whip blur -> 1.4s settled B`); whips `< 0.8s` render as jarring cuts without blur.
- **Snake Cam (`Detail-on-Wide`):** `84°` wide FOV close-to-lens foreground prop (`token`, `remote`, `card`) exaggerates near object scale while keeping background depth active.

---

## 3. Higgsfield GENJUTSU, Realistic Voices & Commercial Logic

### A. Higgsfield GENJUTSU V2V Rules (5 Laws)
1. Short prompts win — describe ONLY the change, not the whole scene.
2. State what changes, then lock everything else (`"Keep everything else the same."`).
3. Point to targets spatially (`"the guy sitting in the chair on camera-left"`, `"the woman in center foreground"`).
4. Label references strictly by upload order (`@Video 1`, `@Image 1`, `@Image 2`).
5. **One change per sentence** (two swaps = two short sentences). Never run `> 4` failed V2V batches — when motion lacks an anchor in `@Video 1`, switch to Image-to-Video with an empty pause frame cut point.

### B. Realistic Voices (`Seedance 2.5`) 4-Layer Design
1. **Accent, Pitch, Emotion & Tone:** Keep speaker's permanent vocal traits identical word-for-word across every clip (`Voice Sheet` consistency).
2. **Micro-Pauses & Audible Breaths:** Script nasal exhales and beat pauses at natural thought transitions so lines never race artificially.
3. **Physical Microphone Proximity:** Voice must thin/recede with physical meter distance — digital zooms alone NEVER change mic loudness.
4. **Grounded Environmental Room Tone:** Real distant birds, street traffic, AC hum, clothing rustle (silence exposes synthetic generation).

### C. Commercial `LOGIC RULE` & `COLOR LOGIC` (`Tesla Roadster` Pattern)
Lock spatial invariants explicitly in commercial multi-shots: vehicle/prop dimensions, who occupies which seat (`"driver seat always occupied by X"`), highlight-clip color targets, and continuous audio ambience across cuts.

---

## 4. Google Flow (`gflow-cli`), Veo 3.1 & Omni 1.2 Engineering

### A. Model Routing Matrix (`flow.google.com`)
| Task / Scene Type | Primary Model & Flags | Why | Critical Quirks |
|---|---|---|---|
| **Multi-Shot Cinema Commercials, Whip-Pans, Crash-Zooms & 360p Agile Runs** | **`--model omni-1.2-flash --resolution 360p --duration 4..8`** | Cheap (`~4–8` credits/clip), native precise duration (`3–15s`), executes kinetic `[Shot 1] -> [Shot 2]` (`4–5s`) AND 3-beat continuous climax match-cuts (`[Shot 1] -> [Shot 2] -> [Shot 3]` at `--duration 8`: e.g., Dutch-tilt stride -> whip crash-push onto hand prop flick -> continuous bullet-time projectile into lens eclipse)! | Keep faces big in close-ups (`>= 40%` frame) to protect eyes; avoid 3 clear frontal faces together (`PROMINENT_PEOPLE` -> blur distant figures or put tinted Y2K shades on staggered background crew); prevent robotic mannequin sync with `"asynchronous staggered weight transfer, loose shoulder bounce, independent non-uniform head nods"` (NEVER use `music`/`hip-hop`/`rap`/`beat`/`808` audio-filter tokens) |
| **Static Close-Up Hero / Multi-Person (`720p`)** | **`--model veo-lite`** *(when explicitly needed at `720p`)* | Higher `720x1280` pixel density & resilient on multi-person stills, avoids `omni-1.2-flash` `PROMINENT_PEOPLE` | Slow `~8s` pacing with weaker fast whip-pan/multi-cut obedience; **NEVER pass `--resolution` (`exit 11`) or `--duration`** (`~10` credits/clip, frame-trim post-gen!) |
| **Start->End Frame (FLF) Interpolation** | Try `--model veo-lite --end-frame ...`; if unsupported/rejected, use **`--model omni-1.2-flash --resolution 360p/720p --duration 4`** | Guarantees pixel-locked hardware/state transitions (`arcade screen -> sparks`, `LCD -> ejected card`, `desk -> red blackout`) | Describe ONLY the timed physical state change (`"At 0.9s: CRT snaps dark..."`), NEVER restate static clothes/walls (`FLF Separation of Concerns`) |

### B. Mandatory `gflow-cli` Production Rules
- **Serial Only, 20s Cooldown, Single Project:** Never run two `gflow` calls concurrently; set `GFLOW_CLI_UPDATE_CHECK=0` & `PYTHONUTF8=1`; share `--project <id>`; sleep `20s` between videos (`5s` between Nano Banana images).
- **WAF Exit `10` (`PUBLIC_ERROR_UNUSUAL_ACTIVITY`):** Immediate HARD STOP zero-retry (wait 30–60 min or switch profile).
- **Prompt Sanitization (`assert_flow_safe` + `assert_deslop_clean`):** Strip ALL banned Flow tokens (`girl|young|lips|mouth|bedroom|bed|chestnut|selfie|tight|raw|exposure|unretouched|earrings|eva|come|glossy|gloss|bulky|knuckles|touching hair`), ALL celebrity/director/brand trigger words (even negated like `"no celebrities"`), and ALL AI-slop boosters (`4K|8K|stunning|perfect|masterpiece|crisp`).
- **Veo 3.1 I2V Change-Only Rule + JSON Schema:** Open I2V prompts with `"Maintain the exact subject, wardrobe, environment, and lighting from the first frame."` and describe ONLY motion, camera, FACS acting, and lighting shifts (`50–140` words). For complex multi-event Veo clips with color drift, use structured JSON (`smixs/veo.md §6`).
- **Frame-Accurate `1.0x` Window Trimming:** Always keep the full Veo `_raw.mp4`, inspect a 6-frame strip across `0.0s..7.5s` to dodge startup blinks or tail drift, then trim accurately (`-ss` AFTER `-i`):
  `ffmpeg -y -i raw.mp4 -ss <t0> -t <target> -c:v libx264 -crf 16 -pix_fmt yuv420p -an out.mp4`
  *(Never pass raw `8s` Veo clips straight into fixed `3s` `setpts` upscalers, or they play sped up at `2.6x`!)*

---

## 5. Take Triage, Stop-Rule Ladder & Symptom Fix Matrix

From `OSideMedia/higgsfield-troubleshoot` + `smixs/fixes-and-skeletons.md`:

### A. Five Verdicts & Stop-Rule Ladder
Assign ONE verdict to every generated clip: **`keep` / `fix-in-post` / `edit` / `re-roll` / `rewrite`**.
- **One Variable Per Retake:** Never mutate 4 things at once on a retake — isolate the broken variable so causality stays known.
- **Stop-Rule Ladder (Earliest Tripwire Wins):**
  1. **2 failed takes with the SAME flaw -> REWRITE** (do NOT re-roll the same broken prompt!).
  2. **3 paid attempts with no clear win -> STOP, diagnose root cause (still vs motion vs prompt), or switch model tier (`veo-lite` / `omni-1.2-flash 720p`).**
  3. **Exit `10` WAF rejection -> IMMEDIATE HARD STOP.**

### B. Symptom -> Root Cause -> Exact Fix Table
| Observed Failure | Root Cause | Single-Action Surgical Fix |
|---|---|---|
| **Crossed / weird / blinking eyes** | Over-constraining pupil symmetry (`EYE_SYNC_LOCK`), small face at `360p`, conflicting look direction, flare over glass rims, or mid-blink clip window | Remove pupil/iris micro-policing; keep face big (`>= 40%` frame); drive eyes with genuine Duchenne emotion or natural off-camera eyelines; re-trim open-eye `-ss <t0>` |
| **Unwanted happy smile in dark/panic shot** | Model cheerful prior on `"shock"` or `"reaction"` | Add positive FACS tension (`AU1+AU4+AU5+AU25`: `deeply furrowed brows, wide alarmed eyes, tense downturned jaw, strict absence of any smile`) |
| **Passport-photo stiff centered look** | Symmetric frontal still + passive camera | Rewrite still with asymmetric blocking, `8°–14°` Dutch tilt, foreground-to-lens prop (`84°` snake cam), located wear/imperfections, shadow-side lighting |
| **`PUBLIC_ERROR_PROMINENT_PEOPLE` (`code 3`)** | `omni-1.2-flash` nanny filter OR director/celebrity words (even negated!) | Switch to `--model veo-lite`, strip `"Hype Williams/MTV/paparazzi/celebrities/prominent people"`, give background extras tinted sunglasses + bokeh |
| **Twins / cloned background extras** | Collective ref phrasing or unseparated lighting | Differentiate wardrobe & shades explicitly (`left: amber rimless + grey puffer; right: dark mirror shades + chrome track jacket`) + `"distinct facial features, unsynchronized motion"` |
| **Static/Sped-up playback or dead motion** | Raw `8s` Veo clip compressed by `setpts` OR prompt wasted tokens on clothes instead of motion | Trim raw clip cleanly to `~target_dur` (`1.0x`) BEFORE timeline assembly; open I2V with `"Maintain frame 1"`, describe ONLY motion (`50–120` words) |
| **Wrong historical hardware / floating parts** | Model invented props from memory | Download clean Wikimedia Commons real photo (`max 2–3 --ref`), verify still at 2x zoom, use FLF `--initial-frame` + `--end-frame` |
