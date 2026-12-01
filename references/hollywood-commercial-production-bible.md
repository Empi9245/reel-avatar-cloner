# Hollywood Commercial & High-Budget AI Film Production Bible

> **Purpose:** Turn any ad concept, short-form commercial, or narrative film from generic "AI slop" into a cohesive, intentional, high-budget directorial piece across screenwriting, production design, art direction, wardrobe, hero props, color script, cinematography, and retention editing.
>
> **Sources Synthesized:** Maxi Made (`Short Drama Screenwriter.md`, `Higgsfield in ChatGPT For Marketing`, `AI Realism Blueprint`, `Tesla Roadster`), `smixs/visual-skills` (`dramaturgy.md`), `0xhughs/director-skills`, `higgsfield-ai/skills` (`COOKBOOK.md`, `marketing-dtc-ads.md`), `fal-ai-community/skills` (`commercial`, `cinematography`), Hype Williams & Dave Meyers commercial visual grammar.

## Table of Contents
1. [The 8-Stage High-Budget Film & Commercial Pipeline](#1-the-8-stage-high-budget-film--commercial-pipeline)
2. [Screenwriting & Short-Form Dramaturgy](#2-screenwriting--short-form-dramaturgy)
3. [Director's Treatment, Production Design, Costume, Props & Color Script](#3-directors-treatment-production-design-costume-props--color-script)
4. [High-Budget Commercial & Music-Video Visual Grammar](#4-high-budget-commercial--music-video-visual-grammar)
5. [Higgsfield & Performance Ad Playbook](#5-higgsfield--performance-ad-playbook)

---

## 1. The 8-Stage High-Budget Film & Commercial Pipeline

Treat generative AI strictly as a **virtual physical film studio**, never as a one-prompt slot machine:

1. **Concept, Story & Premise Audit:** Lock emotional arc, desire/obstacle, hook peak, and premise score (`>= 24/30`) before writing prompts.
2. **Director's Treatment & Color Script:** Define act-by-act visual progression, concrete material+light palettes, camera lens rules, and sound texture.
3. **Production Design, Costume & Hero Prop Bible:** Assign immutable Asset IDs (`CH-001`, `LOC-001`, `PROP-001`, `COST-001`); fetch real-world photos (`Wikimedia Commons`, max 2–3 `--ref`) for historical/real objects; build blank-face/head-cropped character sheets and 16:9 prop sheets.
4. **Golden Keyframes & De-Slop Audit (Gate #1):** Generate stills with capture-pipeline specs + 3+ located imperfections per frame. Inspect 100% of shots via **2x zoomed face/eye/hand crops (`_audit_*_face_zoom.jpg`)** BEFORE generating any video.
5. **Shot-by-Shot Motion Directing & FACS Acting:** Write sealed-document motion briefs (`FOV°`, 1 motivated camera move, km/h speeds, muscle-level FACS Action Units, zero static re-description, zero director/brand trigger words).
6. **Raw Clip Triage & Frame-Accurate Trimming (Gate #2):** Inspect 6-frame strips across every raw clip (`0.0s..end`), verify native `720p` eyes/hands/continuity, and frame-accurately trim (`ffmpeg -i raw.mp4 -ss <t0> -t <dur>`) at `1.0x` speed around blinks or startup artifacts.
7. **Layered Sound Design, Unified Optics & Retention Edit:** Sync diegetic foley (`-6f` J-cuts), `-14 LUFS` sidechain-ducked broadcast mix, unified era-appropriate grain/halation/optics (`ProY2KOptics`), Walter Murch cuts, beat micro-push-ins, and open-loop + seamless rewatch loop.
8. **Continuous Memory Persist:** Log every verified fix, failed pattern, and winning parameter into [community-playbooks-and-learnings.md](./community-playbooks-and-learnings.md) before closing the task.

---

## 2. Screenwriting & Short-Form Dramaturgy

### A. Maxi Made's 4-Part Viral Arc (`Short Drama Screenwriter.md`)
Build every 20s–3m piece on four mandatory parts:
1. **Hook on the Peak (`0–3s`):** Open *in media res* on the loudest conflict, visual absurdity, or irreversible moment — never slow setup. Viewer wonders *"why is this happening?"*
2. **Context & Emotional Swings:** Reveal who wants what, shifting emotional states every beat (`hope -> hit -> chance -> escalation`). Flat explanation triggers immediate swipe-away.
3. **Escalation via Reaction Contrast:** Tension comes from two sides reading the same moment in opposite ways (or two eras colliding). Spell out exact physical movement: who leans in, who pulls back, who freezes.
4. **Cliffhanger or Seamless Loop:** Cut right at the decisive choice/turn so the final frame visually and phonetically plunges back into Frame `0.0`.

**Five Proven Narrative Engines:** Cinderella (underestimated talent gets a chance), Love/Desire Against Odds, Rivalry (two sides fighting over one scarce prize), Hidden Identity, and Turning the Tables (the mocked underdog wins).

**6-Axis Premise Scorer (`1–5` each, max `30`):**
1. *Instant Situation* (`5` = clear from Frame 1, `1` = needs exposition)
2. *Recognizable Feeling* (`5` = universal human emotion like getting scammed/interrupted)
3. *Visible Peak* (`5` = clear physical event: sparks, blackout, ejected card, flex reveal)
4. *Reaction Contrast* (`5` = sharp before/after or multi-character contrast on camera)
5. *Producible Physics* (`5` = 1–3 speaking roles, controlled props, zero chaotic crowd sports)
6. *Format Extensibility* (`5` = easily spawns variations/localization)

### B. Walter Murch's Rule of Six (`smixs/dramaturgy.md`)
Cut in strict priority order (each outweighs all below it combined):
1. **Emotion (51%)** — honors the emotional truth of the beat.
2. **Story (23%)** — advances the narrative or reveals character/stakes.
3. **Rhythm (10%)** — lands on the beat/breath.
4. **Eye-Trace (7%)** — receives where the viewer's eye is already looking on screen.
5. **2D Plane (5%)** — preserves screen direction and axis clarity.
6. **3D Space (4%)** — preserves physical location geometry.
*Corollary:* Cutting fast solely for "pacing" without #1 and #2 yields chaotic AI slop. Always insert a **brief stillness/pause (`0.3–0.5s`) before a climax impact**.

### C. Scene Construction & Subtext (`0xhughs/director-skills`)
- **Scene Transaction:** Every scene answers: Who wants what right now? What resists? First tactic -> Resistance -> Escalation/Reveal -> Choice under pressure -> Changed exit state.
- **Show Through Physical Behavior:** Never write *"she feels annoyed"*; write *"she pulls the red handset two inches off her ear, brows pulled low, staring sideways at the dead receiver."*
- **Dialogue & Voiceover Subtext:** Dialogue pursues a tactic (`deflect`, `expose`, `challenge`, `dare`); it NEVER repeats what is already visible or lectures the theme.

### D. The One-Anchor Principle & Three-Detail Check (`smixs/dramaturgy.md`)
Before generating a single visual, lock **5 Anchors**:
- **One Main Emotion:** e.g., *exasperated frustration flipping into smug liberation*
- **One Visual Motif:** e.g., *paying machines cutting black vs CRT/neon glow giving infinite runtime*
- **One Anchor Object:** e.g., *grooved gold arcade token -> ejected phone card -> gold coin loop*
- **One Break:** e.g., *electrical blackout (`S05 -> S06`) snapping off 2026 monitors into pulsing crimson*
- **One Final Image:** e.g., *oversized gold coin punching the lens back to Frame 1*

**Mandatory Three-Detail Check per Shot (NO "filler beauty shots"):**
Every single shot in a storyboard MUST contain:
1. **Environmental Pressure** (Kurosawa rule — rain-beaded booth glass, cold 2 AM monitor glow, electrical sparks, hazy neon corridor).
2. **Physical Micro-Action** (finger recoiling off buttons, pinky tugging grin corner, squinting brows, slow nod).
3. **Sound Anchor or Visual Motif** (`CLACK` spring kick, breaker thump, optical glint, CRT glow).

### E. Directorial Rules of Set (`Fincher`, `Spielberg`, `Kurosawa`)
- **Fincher Motivated Camera:** Move the camera ONLY when something changes (*decision made, new info revealed, pressure tightening, eyeline trigger*).
- **Spielberg Spatial Clarity:** Even at 1.5s–2.5s commercial pace, keep hero, obstacle, and screen direction readable at a glance.
- **Kurosawa Weather/Environment:** Let lighting, wetness, smoke, and room tone carry the emotional pressure.

---

## 3. Director's Treatment, Production Design, Costume, Props & Color Script

High-budget commercials look "expensive" because all visual departments obey ONE coherent brief before generation starts.

### A. Color Script & Act Progression
Define palette as **concrete material + light + compositional role**, NEVER vague `"cinematic colors"`:
- **Good:** *"Act 1 (2002 Nostalgia Rip-Off): sodium amber `3200K` + arcade cyan spill + hot sparks over muted terrazzo. Act 2 (2026 Subscription Trap): cold `5600K` dark-mode slate snapping violently to pitch black + `650nm` crimson warning light. Act 3 (2001/2026 Payoff Flex): wet concrete reflecting electric cyan + liquid-chrome silver + warm `3800K` 18k gold highlight bloom."*
- **Color Ban Consistency:** If warm yellow/amber is banned in an act, state the ban in every shot of that act.

### B. Production Design & Set Dressing Hierarchy
- **Tactile Surfaces Over CGI Cleanliness:** Demand real wear — scuffed wood cabinets, condensation droplets on booth glass, fingerprints on chrome trim, creased cardstock VHS sleeves, slightly untidy braided cables on a real dark desk.
- **Era Truthfulness (`2002` vs `2026`):** Never depict `"2026"` with 1998 beige floppy-drive CRTs! For `2026`: anodized black ultrabooks, thin-bezel curved OLED/ultrawide monitors, compact 65% mechanical keyboards, braided USB-C cables, ceramic espresso cups.
- **Real-World Prop Grounding:** For authentic historical objects (payphones, transit cards, vintage TVs, remotes), download real **Wikimedia Commons** photographs first, verify them via `read_file`, and supply `max 2–3 --ref` images into Nano Banana 2.1.

### C. Costume Design & Continuity Bible (`CH` / `COST` / `PROP` IDs)
- **Tactile Fabric Physics:** Specify weight, drape, weave, and wear (`heather grey fleece zip hoodie with elbow creases`, `rain-damp navy nylon windbreaker with water beads on shoulders`, `heavy charcoal ribbed-knit crewneck`, `sculpted liquid-chrome nylon puffer with stitched baffle folds`).
- **Multiple-Outfit Arc:** Plan deliberate costume changes across narrative acts (casual 2002 street hoodie -> damp booth nylon -> sleek 2026 dark knit -> Y2K chrome puffer flex) while locking immutable facial traits (`round tortoiseshell eyeglasses, messy high bun with loose wisps, nose freckles, tiny beauty mark below left eye`).
- **Crew Continuity Rule:** Whenever supporting characters recur across scenes (`S08 -> S10a`), lock exact signature wardrobe pairs (e.g., *Left guy: rimless amber shades + dark metallic-grey puffer + chunky silver chain; Right guy: dark mirror wraparound shades + dark chrome track jacket + silver chain*) and feed Shot A directly as `--ref 1` into Shot B.

### D. Hero Props & Prop-State Tracking
Track every Hero Prop's physical state per shot (`coin HELD -> INSERTED`, `card IN SLOT -> 75% EJECTED`, `screen LIT BLUE -> PITCH BLACK`). For recurring detailed hero props (custom grillz, book covers, branded hardware, signature tokens), generate a **16:9 neutral gray 18% product reference sheet** first so texture/typography stay locked across close-ups.

---

## 4. High-Budget Commercial & Music-Video Visual Grammar

When targeting **€500k commercial / iconic Y2K music-video prestige** (Hype Williams / Dave Meyers / MTV golden era):
1. **Ban "Passport-Photo Symmetry":** Generic centered straight-on staring reads instantly as cheap AI slop. Use **asymmetric rule-of-thirds blocking**, **bold `6°–14°` Dutch tilts**, **deep foreground-to-background overlap**, and **off-axis 3/4 angles** when characters are engaged with machines/monitors.
2. **Extreme Wide Proximity (`10–14mm` / `107°–180°` FOV feel):** Push a Hero Prop (token, remote, trapper pinky hand) inches from the curved lens so foreground hands/objects loom large and dynamic while background depth bends organically — WITHOUT shrinking the 9:16 video inside an ugly black circular porthole mask!
3. **Controlled Mixed Light & Atmospheric Haze:** Pair a strong directional key (`3200K` sodium or `5600K` laptop/CRT cyan glow or direct on-camera pop-up strobe) with `20–30%` studio haze catching rim highlights and wet concrete reflections on a dark floor.
4. **Action Peaks Inside Keyframes:** Capture the kinetic *apex* (`sparks flying out of the arcade coin return slot`, `handset snatched off the ear in disgust`, `pinky pulling back the grin corner to flash VVS grillz`) rather than stiff static standing.
5. **Story-First Sound & Pacing Hierarchy:** Follow a stepped **Rhythm Ladder** (`2.1s -> 2.8s -> 1.5s -> 1.4s -> 2.2s -> 2.4s -> silence/impact -> 3.8s -> 3.3s -> 2.8s -> 3.1s loop`), layering diegetic Foley `-6f` ahead of cuts (`J-cuts`), velocity-matched Z-zoom transitions (`cut-the-curve`), and an open-loop hook banner complementary to spoken subtitles.

### B. Tarantino × Robert Richardson × Edgar Wright Commercial Playbook
Unify all scenes so the 30-second commercial feels like **ONE cohesive 35mm movie**, not disconnected AI sketches:
1. **Robert Richardson Lighting & Print Cohesion:** Carve hero hair/shoulders with strong top-down/rear backlight halos balanced by soft bounce fill, deep contrast shadows, Tiffen Pro-Mist highlight bloom, and **ONE shared film LUT/toe-lift/grain grade** across every shot.
2. **Edgar Wright Kinetic Choreography & Match-Cuts:** Drive retention via rapid timed `[Shot 1] -> [Shot 2]` momentum — crash zooms (`>= 0.4s`), lateral whip pans (`>= 0.8s`), FPV portal plunges (`diving into CRT -> emerging in CRT studio`), hand-to-hand graphic match-cuts (`silver rings over laptop -> silver rings pinky grillz`), and J-cut foley bridges (`-6f`).
3. **Tarantino Pulp Structure & Tactile Framing:** Divide acts cleanly with punchy pulp chapter flash cards (`8f` canary-yellow `#FACC15` or crimson cards: `ATTO I / II / III`), dramatic low-angle / trunk-shot POV power framing, fetishized analog props (`coin`, `corded red handset`, `scuffed remote`, `chrome puffer`), and a dramatic stillness drop before the Act III needle drop.

---

## 5. Higgsfield & Performance Ad Playbook

Synthesized from Maxi Made's `Higgsfield in ChatGPT For Marketing`, `higgsfield-ai/skills` (`COOKBOOK.md`, `marketing-dtc-ads.md`), and `fal-ai-community/skills` (`commercial`):
- **Ad Creative 4-Asset Matrix:** (1) *Hook Frame* (product/tension legible `< 1.0s`), (2) *Proof Frame* (macro texture/UI/detail), (3) *Lifestyle Frame* (human reaction + context), (4) *Safe-Zone Conversion Frame* (clean negative space keeping right `150px` clear for TikTok/IG UI icons and top/bottom safe zones).
- **Hook Factory & Winner Mining:** Generate `1` proven middle/body payoff (`S08 -> S10b`), then spin `5–10` opening hook variations around it rather than re-making whole videos blind. Localize winning structures (`1 ad -> 6 language/cultural markets`) swapping props, signage, and voice sheet cleanly.
- **No Unfounded Claims & Research Integrity:** Never fabricate savings/benchmark statistics without verified user proof; when benchmarking competitor ads, analyze mechanics (`hook gap`, `pacing`, `angle`) to invent an original concept — never lightly copy/clone competitor footage.
- **Platform Upload Hygiene:** Export at highest clean bitrate (`< 50 MB`, `1080x1920 @ 30fps`, `aac 48 kHz stereo`), toggle *Upload at Highest Quality* in IG/TikTok settings, apply `AI-generated content` disclosure + `ADV` where required, and use platform-correct CTAs (`commenta "PROMO"` on IG vs `scrivimi "PROMO" in DM` on TikTok).
