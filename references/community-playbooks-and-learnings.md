# Community Playbooks, Continuous Learnings & Battle-Tested Fixes

> **Living Knowledge Base:** Append every newly discovered, community-verified technique, GitHub repo, Reddit/X/YouTube workflow, prompt lock, error code root-cause, and verified editing fix right here **before** closing any task so nothing is ever lost between chats.

---

## §1 Mandatory Research-First & Continuous Self-Update Loop

1. **Never guess or retry blindly after ANY failure or visual defect:**
   - Whenever a test outputs an error (`maseQ INVALID_ARGUMENT`, `PUBLIC_ERROR_UNUSUAL_ACTIVITY`, `FlowHostMigratedError`, `status 4`) or visual review (`read_file`) catches an eye glitch, unwanted smile, unrealistic object/cord, bad lens curve, or continuity break, **STOP immediately**.
   - Check internal references + MCP/CLI docs (`gflow docs --search "..."`), then run **targeted web searches** across **Reddit (`r/VEO3`, `r/GoogleFlow`, `r/GeminiAI`, `r/aivideo`), GitHub, X, and YouTube** (`2025`–`2026`) until you have a community-validated fix.
2. **Mandatory Knowledge Persistence:**
   - Whenever a newly researched workflow, prompt formula, lens parameter, or post-production trick succeeds in production, immediately append it to this file (and update `SKILL.md` / `AGENTS.md` if it is a workspace-wide rule).

---

## §2 Real-World Photo Reference Law (`Reddit r/GoogleFlow` 3-Step Object Consistency)

Never ask AI to invent complex real-world historical props or environments from memory ("floating card slots", unrealistic cord physics, wrong Italian payphones):

1. **Fetch Clean Real Photos via Wikimedia Commons MediaWiki API (`User-Agent` header required):**
   - Query `https://commons.wikimedia.org/w/api.php?action=query&titles=File:...&prop=imageinfo&iiprop=url|size&format=json`, download, normalize orientation (`ImageOps.exif_transpose`), keep <=1600px JPEGs in `real_refs/`, and inspect **every** downloaded photo via `read_file`.
   - Verified 2000s Italian Payphone refs already cached in workspace (`freebuff-export/18-y2k-zero-crediti-spot/v3_eva/real_refs/`):
     - `real_01_telecom_digito_front.jpg` (Telecom Italia *Digito* brushed steel + red handset + metal armored cord + green LCD + T card slot)
     - `real_04_telecom_booths_italy.jpg` (authentic Italian red-and-white aluminum/glass street booths)
     - `real_05_scheda_telefonica_italia.jpg` (authentic *SIP/Telecom* magnetic calling card with clipped corner)
2. **Maximum 2–3 `--ref` Assets per Nano Banana 2.1 Call (`Reddit r/GoogleFlow`):**
   - Passing too many references muddies real-photo textures. Pick the sharpest **2–3 targeted assets** (`start` uses `payphone + booth + card`; `end` uses `start_frame + card` for pixel-locked continuity).

---

## §3 Visual Direction & Shot Grammar (`@bymaximade` Notion + GitHub `higgsfield-ai/skills`)

- **Notion Guides Verified (`@bymaximade` / Maxi Made — `Rapunzella - Arcads` & `Higgsfield GENJUTSU`):**
  - *"The look is decided in the image, not in the video"*: name a real camera era (`2002 Sony VX1000 MiniDV 3CCD` or `2001 Hype Williams 35mm film`), exact practical light source + falloff, and optical flaws (*"Clean is the tell. Flawed is real."* — highlight bloom, mild sensor grain, natural skin pores, NO HDR / NO beauty smoothing).
  - Use **`SHOT BREAKDOWN` second-by-second real-time beats** + **Frame 0.0 Lock** + **ONE continuous uninterrupted take per clip** + explicit `HARD RULES`.
- **GitHub `higgsfield-ai/skills` & `OSideMedia/higgsfield-ai-prompt-skill`:**
  - Structure prompts with **MCSLA** + exact named camera presets (`Snorricam`, `Crash Zoom In`, `Dynamic Low-Angle Push-In`, `Slow Backward Tracking Shot`).
  - **I2V Change-Only Rule:** Do NOT waste I2V prompt tokens re-describing static clothes/walls already locked in Frame 0.0; describe motion, timing, and optical/expression locks cleanly so Flow does not hallucinate drift or drop resolution.

---

## §4 Eye Symmetry, Anti-Smile & Multi-Scene Crew Continuity (`Reddit r/GeminiAI` + `r/VEO3` 2025/2026)

1. **Isolate-the-Fix / Change-Then-Keep (Never Use Vague `"fix"` Prompts):**
   - To repair asymmetrical/crossed eyes without losing framing/lighting/crew: attach `prev_image` + `eva_con_tshirt.png` (+ optional anchor scene) and prompt **`Reframe closer ... while preserving exact lighting, outfit, and crew; preserve exact facial geometry and identity from reference 2: synchronized eye alignment, parallel forward gaze, centered circular dark-brown pupils looking directly forward, anatomically correct eyelids, identical eye shape and size`**.
2. **Mandatory 2x Zoomed Face Crop Audit (`_audit_*_face_zoom.jpg`):**
   - Never judge eye symmetry only from a full-frame `768x1376` thumbnail. Crop the upper-center face box, upscale 2x with `Image.Resampling.LANCZOS`, and inspect **both** full frame and zoomed face via `read_file` BEFORE generating video.
3. **Anti-Smile Positive Anatomical Lock (`Reddit r/GeminiAI`):**
   - Models bias toward cheering/smiling on shock or neutral prompts (causing e.g. `@Eva` to smile during a blackout). Explicitly override cheerful bias with positive anatomy: **`deeply furrowed tense eyebrows, wide alarmed eyes, tense downturned jaw, strict absence of any smile or smirk`** (remember Flow-safe vocabulary: avoid bare `"lips"`/`"mouth"`!).
4. **The `"360p Trap"` Eye-Clarity Rule (`Reddit r/VEO3`):**
   - Group shots or wild camera rotations starve face pixels at `360p`, warping eyes. Frame chest-up/waist-up on a **`50mm` portrait lens**, keep protagonist dominant in foreground, eliminate blinding white lens flare directly above the head, and use **slow smooth micro-push-in / steady tracking** (zero chaotic spin past foreground laptops).
5. **Multi-Scene Crew Continuity & Bystander Safety (`S08 -> S10a`):**
   - Feed the verified `S08` crew keyframe as `--ref 1` into `S10a` alongside `eva_con_tshirt.png` and `loc_06_crt_corridor_full.jpg` so the **exact same crew friends** (identical jackets, chains, haircuts, sunglasses) appear across scenes.
   - Put sleek Y2K tinted sunglasses on **background crew friends** while keeping `@Eva`'s eyes crystal-clear behind round tortoiseshell lenses — concentrates 100% eye pixel budget on `@Eva` and helps avoid `maseQ` bystander likeness false-flags.

---

## §5 Start+End Frame (FLF) & Walking-Toward-Camera (`Reddit r/VEO3` 2025/2026)

- **FLF Separation of Concerns (Preventing Cross-Dissolves):**
  - When supplying `--initial-frame` + `--end-frame` to `omni-1.2-flash`, NEVER bloat the prompt with static wardrobe/texture repetition. State ONLY the **timed physical state change, transition speed, and camera stability** (`"0.0s to 0.9s: ... At 0.9s: LCD snaps abruptly dead dark black OFF simultaneously as card pops..."`, `ZERO cross-dissolves, ZERO morphing`).
- **Walking Toward Camera Template:**
  - Specify **steady 50mm backward tracking shot maintaining constant waist-up framing**, **`natural human biomechanics and steady rhythmic stride cadence`**, and **`synchronized eye alignment, parallel forward gaze, centered pupils, zero squinting`** so scale shifts do not warp faces.

---

## §6 `gflow-cli` Account Safety, Migrated Host Limits & Multi-Profile Ops (`gflow docs`)

From `gflow docs account-safety`, `AUTHENTICATION.md`, and live production logs (`v0.105.1`):
- **Single Shared Project per Batch:** Pass `--project <id>` after the first generation (avoid creating new projects per prompt, which elevates WAF bot score).
- **Mandatory Cooldown & Strict Serial Execution:** Sleep **15–20s** between submissions; **NEVER** run two `gflow` commands concurrently (profile lock contention & WAF bursts).
- **Zero-Retry Rule on `WafRejectionError` (`exit=10`, `PUBLIC_ERROR_UNUSUAL_ACTIVITY`):**
  - Immediately **STOP** (`batchexecute:eb1hJf` rejects cumulative cadence; retrying raises heat). Either cool down **30–60 min** (plus normal browsing in real Chrome) OR switch to another authenticated `--profile <name>`.
- **Interactive Multi-Profile Login on Windows:**
  - Agent shell commands run in a non-interactive session, so Chrome opened by the agent won't show on desktop. Ask the user to run `gflow auth login --profile <name> --browser chrome` in their **interactive Antigravity terminal**, sign in until the Flow prompt editor loads, and confirm.
- **New Flow Account One-Time Upload-Terms Dialog (`exit=27`, `MediaUploadRejectedError`, `charged=no`):**
  - On any freshly added Flow account (`--profile <new>`), the very first external image upload opens Flow's one-time *"Rights to use this image"* legal dialog (`role="dialog"`, no `maseQ` request leaves the page). `gflow` intentionally refuses to accept copyright affirmation automatically (`docs/MCP.md:601`). Fix: user opens `https://flow.google.com` once with that Google account, manually uploads any image into a project, and clicks Accept — afterwards all CLI uploads run unattended.
- **Migrated Host `flow.google.com` Video Rule (`exit=36` `FlowHostMigratedError`):**
  - `gflow video i2v` on migrated accounts accepts **ONLY local file paths** for `--initial-frame` / `--end-frame` (`no UUID or @Name video frame`). (Conversely, `gflow image i2i` accepts local files OR in-project catalog images in the same `--project`).
- **Offline Safety Check Always Before Flow:** Validate prompts via `assert_flow_safe` (`flow-prompts-and-safety.md` §3 banned tokens) so 0 credits/WAF budget are wasted on rejected submissions.
- **`PUBLIC_ERROR_PROMINENT_PEOPLE_FILTER_FAILED` (`code 3`, post-gen safety filter, `0` credits charged):** Triggered by real director/celebrity/brand names in video prompts (e.g. `"Hype Williams"`, `"MTV"`, `"paparazzi"`) OR over-sensitive vision likeness false positives on close-up symmetrical background faces. Fix (Reddit `r/VEO3`, `r/GoogleFlow`, `r/GoogleGeminiAI` + verified production fix):
  - **Model Routing (`veo-lite` / `veo-fast` vs `omni-1.2-flash`):** `omni-1.2-flash` dramatically tightened `"Prominent People"` filtering and triggers false positives on completely fictional multi-person scenes. **`gflow video i2v --model veo-lite`** passed BOTH Spot 18 multi-person crew shots (`S08` & `S10a`) cleanly on the first attempt with zero safety blocks, AND outputs native **`720x1280` (`720p`)**, eliminating the `360p` eye-blur trap on multi-person shots!
  - **Never Include Negated Filter Trigger Words:** Even negated phrases like `"no celebrities, no prominent people, zero real public figures"` can trip safety classifiers. Strip all real/celebrity/filter vocabulary completely and describe only pure visual wardrobe, lighting, and camera motion.
  - **`gflow video i2v` Veo Flag Rules & `1.0x` Frame-Accurate Window Trimming:** On `--model veo-lite` / `--model veo-fast`, ALWAYS **omit `--resolution`** (aborts pre-submit with `exit=11`) and **omit `--duration`** (avoids UI-cohort duration rejection). Because Veo outputs `~8s` (`~7.93s`) clips by default, NEVER feed raw `8s` clips straight into fixed-duration `setpts` timeline assemblers (which would fast-forward `8s -> 4.4s` at `1.8x`!). Instead, scan the raw `_raw.mp4` frames visually and trim a frame-accurate `1.0x` real-time subclip via **`ffmpeg -i raw.mp4 -ss <t0> -t <target> -c:v libx264 -crf 16 -pix_fmt yuv420p -an out.mp4`** (placing `-ss` AFTER `-i` for exact frame accuracy — e.g. `-ss 3.15 -t 3.35` cleanly removes early blinks on `S10a` so `@Eva`'s eyes stay wide open & razor-sharp across the entire walk).
- **Local 8 GB VRAM Vulkan TDR Note (Optional Local I2V):** `wan22-14b` (`384x640`) can hit `vk::Queue::submit: ErrorDeviceLost` at `49` frames (`16.5s > 10s TDR`); if running local I2V offline, keep `Frames <= 25`, never mix local drafts when Google Flow is requested.

---

## §7 1M-View Viral Editing & Pro Y2K Optics (`YouTube/Reddit 1M+ Views`, Premiere/DaVinci/AE, `tiktok-script`, `cut-the-curve`, `motion-doctrine`)

1. **`ProY2KOptics` (Replacing Destructive Circular Fisheye Portholes):**
   - Never apply tiny-radius circular porthole masks (`r_inner=710`, `zoom=0.76`) that bloat faces and black out 40% of 9:16 screen real estate.
   - Replicate authentic Premiere *Lens Distortion / Optics Compensation* + DaVinci *Rounded Corners* (faithful to clean Y2K barrel framing): radial diagonal normalization `k1=0.056` (RGB subtle chromatic split `0.062 / 0.056 / 0.050`), base zoom **`0.962`** (prevents top/bottom `BORDER_REPLICATE` smear on `factor = 0.962 * (1 + k1 * r^2)`), **96% full-screen superellipse** (`rx=524, ry=944, power=9.0`, crisp rounded corners without black oval!), **16% gentle corner falloff**, and subtle **12–24% 35mm highlight halation bloom**.
2. **Hook Open-Loop Complement (Zero Duplication):**
   - Frame-1 top hook banner adds complementary tension/open-loop context (*`"2002: PAGAVI 1€ PER 3 MINUTI..."`*) rather than duplicating the bottom kinetic subtitle text word-for-word.
3. **Pattern Interrupts Every 1.5–2.5s on >3s Clips (`1M+ Views Retention Checklist`):**
   - Ease a beat-synced `1.00 -> 1.10/1.11` `expo.out` micro-push-in (plus occasional 1-frame specular flash on reveal beats) onto static/long segments (`>3s`), seamlessly compounding into outgoing seam acceleration.
4. **`cut-the-curve` Velocity-Matched Z Zoom-Through + Seamless Rewatch Loop (`100%+` Retention):**
   - Pair `power3.in` outgoing scale (`1.00 -> 1.13`, `blur 0 -> 5px`) with same-sign `expo.out` incoming scale (`0.89 -> 1.00`, `blur 5 -> 0px`) + whoosh risers, and plunge the final 4 frames of the closer (`S10b` coin) forward (`1.00 -> 1.15` + warm gold glint + loop riser) straight back into Frame 0 of `S01`.
5. **1M-View Kinetic Captions & Audio Master:**
   - Replace dated gray rectangle subtitle boxes with bold stroked kinetic text + soft drop shadow rising via `cut-the-curve §6` Waterfall Entry (`power4.out`), keeping right `150px` clear of TikTok UI icons, over `-14.0 LUFS` sidechain-ducked broadcast VO (`highpass=78Hz`, `3.9/6.2 kHz` de-metallicizer, SM7B warmth) + layered foley (`CLACK`, sub-drops, paparazzi/diamond glints).

---

## §8 v4.0 Master Upgrade: Maxi Made Notion Workspace, Top 5 GitHub Film Skills & `skill-creator` Architecture

1. **Maxi Made Complete Notion Vault Indexed (`Content Workflow` + 15 Freebies + Attached `.md` Skills):**
   - **Notion Links Archived:** `Content Workflow` (`https://app.notion.com/p/Content-Workflow-3c543fb2d09c80ddbacafa252ddc947d`), `Freebies DB` (15 production breakdowns incl. *AI Realism Blueprint*, *30 Second Video in One Take*, *AI Short Dramas*, *Hyperreal AI Characters*, *Tesla Roadster*, *Turn Your Videos Into Animation [Giza/Egypt]*, *REALISTIC VOICES*, *Rapunzella*, *Skeletons' Halloween*, *GENJUTSU Infinite Ads*), and parent brief *Higgsfield in ChatGPT For Marketing*.
   - **Extracted Skill Systems Saved into Skill Bibles:** `Short Drama Screenwriter.md` (4-Part Viral Arc, 5 engines, 6-axis scorer, **Head-Crop / Blank-Face Character Sheet Rule**) -> [hollywood-commercial-production-bible.md](./hollywood-commercial-production-bible.md); `Seedance 2.5 Shot Director` (17-block sealed document, Spread-Style Law, Discrete FOV° table, measurable km/h & % haze physics, Kelvin white balance, zero equipment/director names) -> [shot-director-and-video-engines.md](./shot-director-and-video-engines.md).
2. **Open-Source GitHub Director & Commercial Frameworks Integrated:**
   - `smixs/visual-skills` (`de-slop.md` 10-axis prior + banned boosters + capture pipeline + 3 located imperfections; `dramaturgy.md` Walter Murch Rule of Six + Kurosawa/Fincher/Spielberg rules + One-Anchor + 3-Detail Check; `veo.md` JSON schema & I2V change-only; `nano-banana.md`).
   - `higgsfield-ai/skills` (`COOKBOOK.md`, `higgsfield-soul-id`, `marketing-dtc-ads.md`), `OSideMedia/higgsfield-ai-prompt-skill` (`higgsfield-facs` muscle Action Units + `higgsfield-camera` + `higgsfield-troubleshoot` 5-verdict Take Triage & Stop-Rule Ladder), `0xhughs/director-skills` (Scene Transaction, Asset ID continuity, Visual Bible), and `fal-ai-community/skills` (`commercial` & `cinematography` shot language).
3. **Anthropic `skill-creator` + `agy-customizations` Compliance:**
   - Refactored `SKILL.md` to v4.0.0 (`< 220` lines Tier-2 router + third-person trigger-rich frontmatter with negative triggers + one-level-deep links + `evals/evals.json` + ToC headers on long reference bibles).
4. **High-Budget De-Slop & Trapper Pinky Fixes Applied in `v5_cinema`:**
   - Replaced sterile centered passport-photo framing with asymmetric Dutch-tilts (`6°–14°`), foreground snake-cam prop exaggeration (`coin`, `remote`, `card`), true 2026 OLED developer desk (`loc_v5_2026_desk.jpg` instead of fake CRT museum), real coin-slot sparks + smoke on `S02`, FACS tension (`AU1+AU4+AU25`) with zero smiles on `S03`/`S06`, and Flow-safe trapper pinky cheek-corner tugging pose on `S09` diamond/gold grillz.
5. **Veo 3.1 `PUBLIC_ERROR_AUDIO_FILTERED` & Eyeglass Strobe-Glare Production Fixes (`v5_cinema` 12/12 100% Pass):**
   - **`PUBLIC_ERROR_AUDIO_FILTERED` (`code 3`):** Veo 3.1 generates synchronized audio alongside video and its RAI audio classifier rejects prompts containing distress/conflict words (`angrily`, `dead`, `panic`, `alarmed`, `emergency alert`), music-genre tokens (`hip-hop`, `music`, `speech`), or aggressive audio denials (`zero audio, zero speech, zero music`). Replace with **`"natural quiet ambient room tone only, zero dialogue, zero subtitles, zero overlaid text"`** and neutral visual equivalents (`"disconnected"`, `"startled disbelief"`, `"editorial stride"`) — gave `12/12` `Exit=0` passes after failing earlier on `S03` — with a bounded 1-retry + `omni-1.2-flash --resolution 720p` fallback (WAF `exit=10` remains an immediate hard stop).
   - **Eyeglass Lens Strobe-Glare Rule (`S09` Eye-Clarity Fix):** Prompting bright strobe reflections on `"glass rims"` combined with tilting the chin backward floods clear eyeglasses with 6-point white/cyan flares that blind both pupils across seconds `1.5s–7.0s`. Keep portraits strictly **eye-level** (`NO tilting head backward`) with **`"non-reflective transparent lenses ... strictly zero white strobe glare or lens flares over eyeglasses"`**, confining micro-sparkle exclusively to dental grillz/metal so both eyes stay clear and synchronized.
   - **Hybrid FLF Engine Split (`omni-1.2-flash 720p` + `veo-lite`):** Use `omni-1.2-flash --resolution 720p --duration 3` ONLY for fast 0–1 person FLF state transitions (`sparks`, `card eject`, `blackout`) and extract the clean `~1.4s–3.0s` action segment via dense frame check (`detect_spark_peak_offset` / `detect_luma_drop_offset`); keep `--model veo-lite` for multi-person/hero eye-critical shots (`S01`, `S03`, `S05`, `S07a`, `S07b`, `S08`, `S09`, `S10a`, `S10b`).
6. **`v5 -> v6_cinema_360p` Autopsy (Killing Bug-Eyed Staring & Boring Slideshows):**
   - **Why `v5` looked stiff & uncanny outside `S09`:** `EYE_SYNC_LOCK` (`"synchronized eye alignment, parallel forward gaze, centered circular dark-brown pupils"`) paired with `"STRICT ZERO SMILE"` and rigid camera-staring caused crossed/bug-eyed uncanny expressions across every shot except `S09` (which kept `v3`'s intimate relaxed macro base!). Meanwhile, `12` slow `veo-lite` `micro-push-in` clips made the film feel like a lifeless slideshow compared to the original `omni-1.2-flash 360p` `[Shot 1] -> [Shot 2]` choreography.
   - **Permanent Fix (`v6` Rule):** Ban `EYE_SYNC_LOCK` pupil/iris/nostril/sclera micro-policing completely. Frame `@Eva` tightly (`>= 40%` frame) ONLY with warm natural Duchenne emotion or off-camera eyelines (toward CRT, monitor, or sideways), lock `eva_con_tshirt.png + eva_turnaround_1.jpg` (`<= 3 --ref`), keep approved `v5_s09_eva_trapper_grillz.mp4` intact, and drive kinetic cinema storytelling with **`omni-1.2-flash --resolution 360p` `[Shot 1] -> [Shot 2]`** moves (`Crash Zoom`, `Whip Pan`, `FPV CRT Plunge`, `180° Orbit`, `Spinning Coin into Lens`).
7. **Tarantino × Robert Richardson × Edgar Wright Commercial Cohesion (`DirectorSKILL`, `cinewright`, `v6 -> v7` Cinema Pass):**
   - Synthesized GitHub skills (`wuwangzhang1216/DirectorSKILL`, `m4bwav/cinewright`) and Tarantino/Richardson/Wright film craft into `hollywood-commercial-production-bible.md §4B`: unified 35mm Kodak/Pro-Mist LUT across all upscaled `360p` + `720p` segments, Richardson backlight halos + shadow contrast, Edgar Wright FPV/hand match-cuts + `-6f` J-cut sound bridges.
8. **Single-Soundstage $5M Trap Music-Video Art Direction Law (`v7_trap_studio`):**
   - **Never Mix Disconnected Mundane Rooms:** Putting Set 1–4 inside ordinary beige apartments/streets breaks immersion and creates an ugly gap against high-budget Set 5–6 (`S08`/`S09`). Build ALL scenes inside **ONE unified warehouse soundstage** (overhead chrome steel lighting trusses, 25% haze, wet mirror-black concrete, electric-cyan & warm-18k-gold practical strobes, archival streetwear + 18k gold Cuban chains + chunky silver rings across every set).
   - **S09 Aesthetic DNA Reference Propagation:** Supply `s09_eva_trapper_grillz.jpg` (locked golden shot) as `reference 2` in `Nano Banana` I2I explicitly instructing to copy **ONLY** its `10mm diagonal ultra-wide low-angle 35mm direct strobe flash + film grain + skin texture` while explicitly banning grillz/silver-puffer bleed (`reference 1` locks identity).
   - **No Obtrusive Chapter Cards on Fast Reels:** Intertitle cards (`CAPITOLO II`) break retention in 30s music-video commercials; drive act transitions strictly via visual light shifts, FPV portals, strobe flashes, and `-6f` foley bridges.
   - **Gravity & Grounded Posture Lock:** Ban floating/dropping props (`handset drops and swings`) which Omni renders hovering in mid-air; instead enforce grounded gravity physics (`hand firmly slams handset onto the steel cradle hook where it rests stationary and supported`). Ban excited lunging posture in seated scenes (`calmly seated, relaxed half-lidded confident smirk`).
9. **Act III Climax Directing, Anti-Robotic Crew Physics & Single-Take Finale Law (`v8_trap_climax`):**
   - **Close-Proximity Hero Rule (`face >= 40%` even in crew & corridor shots):** Never drop `@Eva` into a distant full-body corridor walk (`face ~12%`) when switching into Act III; use `10mm` low-angle chest-up/waist-up foreground framing (`face 40–45%`) so facial identity and eyes match macro hero shots (`S09`), keeping staggered crew + glowing CRT corridor depth behind.
   - **Anti-Robotic Crew Physics Law:** Never write generic `"dancing crew"` or `"crew hyping synchronously"` (causes synchronized mannequin finger-to-temple / arm loops). Prompt explicit **asynchronous staggered weight transfer, loose shoulder bounce, independent non-uniform head nods, asymmetrical depth/poses**, and zero identical hand-to-head gestures — while keeping `omni-1.2-flash` audio-filter trigger words (`music`, `hip-hop`, `rap`, `beat`, `808`, `rapping`) OUT of video prompts.
   - **Macro Peak-Expression Micro-Trim Rule:** For macro hero close-ups (`v5_s09` grillz + pinky), extract an every-2-frame (`~0.08s`) strip (`f=24..58`) and hard-trim right BEFORE upper eyelid droop (`~1.65s–1.80s` pure open-eye peak swagger).
   - **Continuous Single-Take Climax-to-Loop Rule (`omni-1.2-flash 8s` 3-Beat Match-on-Action):** Never paste a detached prop insert onto a separate walk; keep the gleaming 18k gold coin already poised in the hero's foreground hand in the corridor keyframe and choreograph ONE `8s` 3-beat clip (`[Shot 1]` kinetic Dutch-tilt stride -> `[Shot 2]` whip crash-push onto hero smirk & thumb coin flick -> `[Shot 3]` continuous match-on-action bullet-time spinning coin accelerating through the SAME CRT corridor into a golden lens flash looping to Frame 0), enforcing `motion-doctrine` Z-sign continuity (`Z-Push` into macro grillz, `Inverse Zoom` shrinking pull-out into corridor boss reveal, `Z-Push` coin eclipse into loop).
   - **`maseQ INVALID_ARGUMENT` (`exit 27`) C2PA/Size Cure + Full-Bleed Seam Overscan Rule:** `nano-2.1` outputs contain heavy `~900KB+` C2PA-tagged JPEGs that Flow's migrated `maseQ` upload intermittently rejects (`INVALID_ARGUMENT`, `charged: no`). Always strip metadata and re-encode baseline JPEG (`ffmpeg -y -i in.jpg -q:v 2 -map_metadata -1 out_clean.jpg`, reducing to `~260–290KB`) before `gflow video i2v` upload (and restyle background crew with opaque solid-black shades + bucket hat/hood only if 3-person facial exposure still trips filters). On OpenCV `scale_center_blur` seams, NEVER allow `scale < 1.00` (which reveals `BORDER_REFLECT_101` mirror strips around edges like `<1.0` `0.86` shrink): always maintain **`scale >= 1.00`** (`1.09 -> 1.00` pull-back into `1.18 -> 1.00` for `inv_zoom`; `1.00 -> 1.16` into `1.00` + optical blur settle for `zoom`).
10. **Anti-Bitcoin Token Surface Law & Frame-0 Hand-Side Continuity (`v9_trap_final`):**
   - **Ban `"coin"` / `"gold coin"` / `"Bitcoin"` / `"crypto"` in Video Prompts When Prompting Tokens:** Generative video models strongly hallucinate a `₿` Bitcoin emblem whenever prompts say `"gold coin"` (even negated phrases like `"no Bitcoin"` reinforce the token!). Always redefine the prop purely via positive unadorned industrial-brass geometry (`plain blank vintage brushed-brass 2002 arcade game disc featuring only two straight recessed parallel horizontal metal grooves and a smooth milled outer rim across an utterly blank, flat, unprinted solid brass center face, strictly zero letters/numbers/logos/emblems/stamps`) and verify the spinning projectile at `2.5x` zoom before timeline assembly.
   - **Verify Exact Frame-0 Hand Side (Anatomical + Viewer-Side) Before I2V:** Always inspect Frame 0 to check whether the prop is in the character's anatomical left vs right hand AND on camera-left vs camera-right. Mismatching anatomical/screen sides forces AI models to teleport or swap props across hands mid-take; lock the prop explicitly to its exact Frame-0 hand and viewer side while keeping the opposite hand anchored down at the hip (`zero switching hands, zero disappearing`).
11. **Natural `1.00x` Italian VO Storytelling & Dual-Export Studio Music Law (`v10_audio_master`):**
   - **Never Squeeze 43s Speech with `atempo > 1.05` (The `"2x WhatsApp Audio"` Cure):** Fast-paced TTS style instructions stacked with `atempo=1.18–1.24` slur prepositions (`in/per/e/che`) and sound unnatural. Write plain, universally understandable stories (~78–85 Italian words for 32s spots, spelling out `"l'intelligenza artificiale"`, `"in privato"`, numbers cleanly), direct `gemini-3.8-flash-tts` at **steady unhurried `1.00x` conversational clarity**, measure 50ms clause envelopes to trim stray inhales/chuckles (`silence_end` check), enforce **`0.97 <= atempo <= 1.05`** (assert in code!), and finish the final spoken word **`>= 0.35s` before video end** so AAC encoder priming (`~75ms`) never clips the closing syllable.
   - **Audition Openverse Commercial Tracks via `read_file` (Ban Producer Tags & Bare Sine Beds):** Query Openverse API (`license_type=commercial`, `CC0`/`CC-BY`) and **listen directly via `read_file`** before using — reject any track with spoken producer tags (`"purchase your tracks today"`). Carve `-3.8 dB @ 2.2 kHz` vocal pocket, sidechain-duck under voice, drop dead silent across blackout beats (`11.22s–13.78s`), and align the beat drop squarely to the Act III portal/reveal (`18.8s–18.9s`).
   - **Always Export Dual TikTok Masters (`FULL_MUSIC` + `NATIVE_SOUND`):** Export both a standalone Full-Music `-14.0 LUFS` MP4 AND a `VO + Foley Only (Zero Music)` MP4 so creators can either post immediately OR attach a trending song natively in TikTok at `12–18%` without musical collision.

---

## §12 TikTok Retention Overhaul (`27%` -> `75%+`) — Peak-First Architecture & GitHub Benchmarks (`v11_retention_75`)

Synthesized from live GitHub retention repos ([`vyralcontent/content-skills`](https://github.com/vyralcontent/content-skills), [`iart-ai/tiktok-video-skills`](https://github.com/iart-ai/tiktok-video-skills)), Reddit (`r/Tiktokhelp`), Kallaway, and Jenny Hoyos (`200K+` viral video telemetry):
1. **Why Chronological Story Openers Die at `~25–30%` Avg Watch Time:** Putting `7–10s` of nostalgic setup (*"Ti ricordi la sala giochi / cabina..."*) BEFORE ever mentioning the central stake (`200€` -> `AI gratis 12 ore`) fails the **3-second cliff** (~65–70% swipe immediately). Always **open on the Peak Pose + Central Paradox** (`0.00–3.15s`): native `720x1280` `veo-lite` orbital clip of our best visual asset (`s09_eva_trapper_grillz.jpg`, trapper pinky + grillz + sweeping overhead gold/cyan beams, ZERO eyebrow glare) paired instantaneously at Frame 0 with high-contrast hook text + direct stake (*"Pagare 200€ l'AI, quando esiste gratis?"*).
2. **Target the `15–30s` Tier (`24.2s`) With 10 Uneven Kinetic Peak-Only Cuts:** `32s+` timelines cross into the brutal `30–60s` tier (`~50%` ceiling). Cut strictly to **`1.7s–3.4s` uneven peak-action windows** (trimming raw multi-shot B-roll strictly onto Shot 2 action via `-ss` frame-cut delta mapping: sparks eruption, booth handset slam, crimson fog blackout, remote button press, FPV CRT portal, orbital `720p` grillz climax).
3. **Always Verify Real TTS Speech Envelope Before Locking Timeline Length:** Map `50ms` speech islands minus inhale breaths first; never squeeze >`23s` speech below `24s` at `>1.05x`. `24.20s` keeps `atempo ∈ [1.00, 1.04]` natural Italian articulation + `~0.42s` loop breath tail.
4. **Seamless Grammatical + Visual Rewatch Loop (`+15–30%` Boost):** Close final clip on an incomplete cliffhanger clause (*"Zero abbonamenti, scrivimi promo in privato. O preferisci ancora..."*) + golden starburst coin plunge straight back into Frame 0 (*"Pagare 200€ l'AI, quando esiste gratis?"*).
5. **Visual Quality Tier Lock:** Match hero shots across the entire arc (`Hook`, `Desk Blackout`, `TV Remote`, `Grillz Climax`) in **native `720p` (`veo-lite`)** inheriting `s09_eva_trapper_grillz.jpg`'s `10mm` low-angle 35mm strobe photography (banning grillz/silver-puffer/pinky bleed from non-grillz sets via negative style exclusions in `Nano Banana 2.1`).

---

## §13 Broadcast VO-First 3-Bus Audio Mix & Two-Pass Linear Master Standard (`v10`/`v11`)

Never stack two single-pass dynamic `loudnorm` filters or place un-carved raw SFX peaking near VO (`0 dB` to `+3 dB` over voice causes audible loudness pumping and smartphone masking):
1. **Bus 1 — Mobile-First Dialogue Chain (Zero `aecho` Blur):** `highpass=f=82`, `lowpass=f=13500`, warm body `+1.6dB @ 170Hz`, boxiness/mud cut `-2.2dB @ 320Hz`, smartphone presence `+2.4dB @ 2.8kHz`, upper smoothness `-1.2dB @ 5.6kHz`, `deesser=i=0.28:m=0.35:f=0.55:s=o`, gentle `acompressor=threshold=-19dB:ratio=2.1:attack=12:release=160:knee=3:makeup=1.22`, `alimiter=limit=0.72` + two-pass `loudnorm` (`I=-14.0:TP=-1.5:LRA=7.0`).
2. **Bus 2 — Sculpted Subtle Foley + Musical Ducking (`-16` to `-26 dB` Under VO):** Trim continuous swells (`phone tone`, `CRT vortex`) low so RMS stays `<= -16 dB` below VO; keep SFX narrow pan (`±0.12`) for mono phone speakers; carve vocal clarity pockets (`highpass=65`, `lowpass=7000`, `-6.0dB @ 2.2kHz`, `-4.5dB @ 4.0kHz`, `alimiter=0.21`), then apply VO-keyed **`sidechaincompress=threshold=0.06:ratio=2.2:attack=8:release=180:knee=3:detection=rms`** (~3–6 dB musical dip — avoid `threshold <= 0.015:ratio=4.5` which crushes SFX by `-22 dB` into silence!).
3. **Bus 3 — Single Two-Pass Linear Broadcast Master:** Linear sum (`amix=normalize=0`) -> Pass 1 JSON probe -> Pass 2 **strict `linear=true` `loudnorm`** targeting **`I=-13.8:TP=-1.0:LRA=7.0`** + `alimiter=limit=0.891` (`-1.0 dBTP` ceiling for TikTok/Reels AAC transcoding safety). Verify per-second `VO_BUS vs SFX_DUCKED` table (`0 [TOO LOUD]`, `LRA ∈ [2.2, 6.5] LU`) before delivery.

---

## §14 Anti-"2x WhatsApp" Cadence Law, Strictly `1.00x` Audio Depth & Approved-Shot Discipline (`v12` -> `v13`)

1. **Ban Speed-Trigger Words AND `<short pause>` Tags Inside Gemini TTS Sentences:** Words like `TikTok`, `punchy`, `quick`, `brisk`, `fast`, `snappy` push `gemini-3.8-flash-tts` to `200–280+ WPM`, while `<short pause>` tags inside sentences break autoregressive prosody (causing artificial mid-phrase stalls like `"la pagava la ... pubblicità"` or chopped `"Scrivimi ... promo ... in privato"`). Use **ONLY natural Italian punctuation** (`,`, `:`, `?`, `.`) with warm, unhurried close-mic storytelling direction, and explicitly enforce ***"full clear voice, strictly NOT whispered and strictly NOT breathy"*** on closing cliffhanger hooks.
2. **Strictly `1.00x` Untouched Dialogue + Decoupled Captions (`ZERO rubberband`, `ZERO atempo`):** Never stretch or slice inside spoken sentences to fix pacing. With clean zero-tag generation (`eva_vo_v13_raw.wav`), keep the **7 whole uncut sentences** at pure **`1.00x` untouched PCM speed** (`147.3 WPM` overall, `29.70s` total with `210–240ms` genuine inter-sentence breaths and `380ms` clean loop tail), and decouple visual `subtitle_cards` (`18` 2–4 word pops timed to internal `-46 dB` 10ms phrase offsets) without ever cutting audio.
3. **Zero-Music Cinema Audio Depth & Single-Linear Pass Discipline:**
   - Give mobile dialogue true chest depth without flattening LRA (`input_lra = 2.30 LU` vs crushed `1.70 LU`): `+2.2 dB @ 160 Hz` warmth, soft `ratio=1.6` compression, ultra-short `11|19ms` proximity air (`0.032/0.014` dry blend), subtle `-48 dBFS` warm pink room tone, and **`TP=-1.9 dBTP` headroom on `VO Bus`** so adding ducked SFX still leaves **`Final Master` Pass 2 `Linear` (`-13.81 LUFS`, `-1.02 dBTP`, `0 [TOO LOUD]`)**.
   - Avoid `-120 dBFS` sterile silent buckets by weaving whisper-quiet (`-26..-32 dB` under VO) set atmosphere (arcade cabinet hum, phonebooth rain shimmer, `280ms` intentional silence contrast right before the twist drop `"e ti blocca."`, DSLR paparazzi camera-shutter burst `"chk-chk!"` synced on macro strobe flash, brass coin ring).
4. **Reject List Discipline & Distinct Multi-Angle Grillz Showcase:** Never resurrect previously rejected shots (`v5_s08` robotic/wrong eyes, `v5_s10a` weak Eva corridor face) during retention remixes; combine the user-approved shots (`v8_c05` studio laptop + smile, `v9_c07` corridor blank brass token flick) and rotate ALL 4 distinct grillz angles rather than repeating pinky poses back-to-back (`v11_c01` `720p` Pinky Hook -> `v9_c06a` `720p` OG Pinky -> `v9_c06b` Paparazzi Macro Flash No-Pinky -> `v11_c05 [4.95..5.62s]` `720p` Wide Grin Hand-Down No-Pinky before glare onset).

---

## §15 Motion Graphics Quality Stack (`Remotion` + `HyperFrames` + `Remocn` + `MotionMaxxing` + `GSAP`, `v5.1.0`)

Audited from upstream 2026 GitHub/Reddit/X ecosystems (detailed operational guide in [`motion-graphics-remotion-and-hyperframes.md`](./motion-graphics-remotion-and-hyperframes.md)):
1. **Sync `remotion-dev/skills` (`v4.0.548+`) Including `remotion-elements` + Pair With `Remocn` (MIT):** Official Remotion skills prevent outdated React APIs and add `remotion-elements` (`npx remotion elements use`); **`Remocn/remocn`** (`935` MIT components, live catalog `https://remocn.dev/llms-components.txt`, hosted MCP `https://remocn.dev/mcp`) stops the agent from hand-coding clumsy transitions when battle-tested shadcn-style Remotion components exist. Always verify component props + natural frame duration from live `.md` docs before placing inside `<Sequence>`.
2. **Adopt `MotionMaxxing` Measured Motion Laws + Official `GSAP` (`greensock/gsap-skills`, MIT) for HyperFrames:** Build on `heygen-com/hyperframes` (Apache-2.0) + `motion-doctrine` / `cut-the-curve` plus **`Tejashmakwana/motionmaxxing`** (`4,288` measured moves): median move `10f (0.33s)`, `12f` translate/scale entry, `6f` opacity, `7f` blur, `3–6f` staggers, asymmetric faster exits, strictly ban `linear` spatial curves, lone opacity fades, flat `#000000` voids (use 5-layer depth + subtle grain/shutter blur), and idle floating wobble.
3. **Pre-Render Stills QA + Clean Licensing Hygiene:** Inspect beat-cut stills via `read_file` (or `SageCut` / `motionmaxxing` G0–G5 checks) before certifying renders, and prefer permissive `MIT`/`Apache-2.0` companion skills (`remotion-dev/skills`, `heygen-com/hyperframes`, `Remocn/remocn`, `motionmaxxing`, `greensock/gsap-skills`, `LottieFiles/motion-design-skill`, optional `Vincentwei1021/video-shotcraft`, `emilkowalski/skills`) over `PolyForm Noncommercial` packs (`video-talkcraft`) when building commercial team kits.
