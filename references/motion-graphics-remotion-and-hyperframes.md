# Motion Graphics & Animation Craft: Remotion + HyperFrames + Anti-Slop Stack

Load this bible whenever producing **motion-heavy Reels, launch spots, UI/SaaS demos, kinetic typography, Remotion `<OffthreadVideo>` 3D pop-out PIPs, or HyperFrames HTML/GSAP scenes** (Formats #1, #2, #3, #4).

---

## 1. Engine Selection Matrix (`Remotion` vs `HyperFrames`)

| Criterion | **Remotion (React + TypeScript)** | **HyperFrames (HTML + CSS + GSAP)** |
|---|---|---|
| **Best For** | Formats #1/#3/#4, true-alpha `<OffthreadVideo transparent />` 3D VP9 PIP overlays, word-level synced subtitles (`remotion-captions`), data-driven multi-variant renders | Launch films, explainers, kinetic typography spots, Figma-to-video (`figma`), exact frame remakes (`reverse-any-video`), standalone HTML compositing |
| **Animation Model** | Pure functions of time: `useCurrentFrame()`, `useVideoConfig()`, `spring()`, `interpolate()` with mandatory clamping | Seek-safe paused timelines (`gsap.timeline({ paused: true })`) scrubbed frame-by-frame |
| **Component Registries** | **`remotion-elements`** + **`Remocn`** (935 MIT components) + optional **`video-shotcraft`** (150 Apache-2.0 shot cards) | **`hyperframes-registry`** (~450 editable blocks) + **`greensock/gsap-skills`** |
| **Commercial License** | Free for individuals & <=3-person teams; paid company license above 3 people (`remotion-license`) | **Apache-2.0** (free for teams of any size) |
| **Prerequisite CLI** | **Node.js >= 18 + npm/npx** (`npx create-video@latest`) | **Node.js + Chrome/FFmpeg** (`hyperframes` CLI) |

---

## 2. Universal Anti-Slop Motion Craft Laws

Code syntax rarely ruins AI motion graphics — **missing motion-design decisions** do (`linear` easing, lone opacity fades, simultaneous entrances, empty black voids, and idle floating wobble). Enforce these measured laws across both engines:

### A. Measured 30fps Timing Defaults *(4,288 Pro Moves Dataset — `motionmaxxing`)*
- **All moves pooled:** median **`10f` (`0.33s`)** (`13%` are crisp `2–3f` snaps; only `12%` exceed `1s`).
- **Standard entry durations at 30fps:**
  - `translate X / Y`: **`12f` (`0.40s`)** (typical travel ~`5–8.5%` frame or partial-frame `~12%`)
  - `scale`: **`10f` (`0.33s`)**
  - `rotation`: **`11f` (`0.37s`)**
  - `opacity`: **`6f` (`0.20s`)**
  - `blur`: **`7f` (`0.23s`)** (`~5–10px` on text, `18–20px` on full-frame optical transitions)
- **Asymmetric Exits:** Exits run faster and tighter than entrances (`~10f` scale, `10–14f` translate).
- **Mandatory Staggering:** Nothing important lands all at once. Lists, words, grid items, and UI cards stagger by **`3–6f`** (`0.10–0.20s`) per element (cascade faster for light tokens, slightly wider for heavy cards).

### B. Non-Negotiable Easing, Clamping & Compound Entrances
- **Ban `linear` motion** on spatial moves, scales, or UI elements (reserve linear only for continuous film grain, background marquee drift, or deliberate mechanical counters).
- **Ban lone opacity fades:** Every focal entrance combines **2+ properties** (e.g., `opacity` + `translateY` + subtle `scale` or Gaussian blur resolve).
- **Mandatory Remotion clamping:** Every `interpolate()` call MUST include `extrapolateLeft: "clamp", extrapolateRight: "clamp"` (or use `spring()` presets via `useVideoConfig()`).
- **Measured Curves over Generic `ease-in-out`:**
  - Entrances decelerate fast and land softly (`softLand` / `snapSettle` / `power3.out` / `power4.out` / tuned `spring`).
  - Exits accelerate out cleanly (`accelExit` / `power3.in`).
  - Velocity-matched scene seams (`cut-the-curve` / `motionmaxxing`): match directional velocity across the cut (`power4.in` exit -> instant handoff into `power4.out` entry on the same axis).

### C. Vector Continuity & Anti-Idle-Wobble (`motion-doctrine`)
- **The Vector Law:** How the outgoing element exits dictates how the incoming element enters (including **Z scale-sign continuity**: pushing in >`1.00` continues forward `>1.00`, inverse zoom pulls back `<1.00` without mirror-border tears).
- **Ban Idle Wobble / Purposeless Breathing:** Elements on screen must *perform* narrative intent (press, reveal, highlight, route), never drift aimlessly like a floating screensaver.
- **Stillness Before Climax:** Hold deliberate `3–6f` visual calm (paired with brief audio pause) right before the hero punchline or product reveal so the hit registers.

### D. The 5-Layer Visual Depth Stack (Cure Flat Digital Vector Look)
Construct every motion scene bottom-to-top using distinct visual layers:
1. **Lit / Textured Ground Surface:** Subtle radial falloff, architectural grid, tactile paper/matte/glass gradient — NEVER a flat hex color swatch or pure `#000000` void.
2. **Hero Media / Subject:** In Remotion, ALWAYS use `<OffthreadVideo>` (never raw HTML `<video>`) for stutter-free frame-accurate renders; apply subtle Ken Burns drift (`1.00 -> 1.06`) on still screenshots.
3. **Kinetic Typography & UI Cards:** Grounded drop shadows, high-contrast scannability, real product captures/tokens (never generic placeholder boxes).
4. **Unified Color Grade:** Shared palette tokens (`theme` root object / CSS variables).
5. **Subtle Grain, Vignette & Optical Shutter Blur:** Light noise texture + edge vignette + motion/shutter blur on fast sweeps to strip sterile vector harshness.

---

## 3. Component Registries (Never Hand-Code Solved Visuals)

Always inspect existing reusable motion components before authoring transitions, kinetic type, backgrounds, or UI demos from scratch:

1. **Remotion Official Elements (`remotion-elements`):**
   - Browse live Element libraries: `https://www.remotion.dev/elements/libraries.md`
   - Register in Studio: `npx remotion elements add-library <library-url>`
   - Install source into your project: `npx remotion elements use <element-url>`
2. **Remocn — "shadcn/ui for Remotion" (`Remocn/remocn`, MIT, 935+ components):**
   - Scan live catalog before guessing component names or props: **`https://remocn.dev/llms-components.txt`**
   - Read exact component docs by appending `.md` (e.g., `https://remocn.dev/docs/transitions/whip-pan.md`). Never guess prop names or natural duration (`SILENT CLIPPING` risk).
   - Install editable source into `components/remocn/`:
     ```bash
     npx shadcn@latest add @remocn/<component-name>
     ```
   - Optional hosted read-only MCP for search & docs: `https://remocn.dev/mcp`.
3. **HyperFrames Registry (`hyperframes-registry`, Apache-2.0, ~450 blocks):**
   - Install editable transitions, overlays, titles, charts, CRT/grain looks, and camera rigs via `hyperframes add`.
4. **GSAP Official Timeline Core (`greensock/gsap-skills`, MIT):**
   - Use `gsap-core`, `gsap-timeline`, and `gsap-plugins` alongside `motion-doctrine` and `cut-the-curve` for crisp seek-safe HyperFrames timelines.
5. **Optional Community Libraries:**
   - **`Vincentwei1021/video-shotcraft`** (Apache-2.0, 150 Remotion shot cards for product promos).
   - **`emilkowalski/skills`** (MIT, interface polish & micro-interaction craft).
   - *(Note: avoid bundling `PolyForm Noncommercial` repos inside commercial client packs unless your use case is strictly non-commercial.)*

---

## 4. Pre-Render Anti-Slop QA Checklist (`Never Ship`)

Before marking any Remotion or HyperFrames render finished:
- [ ] **Zero HUD / Chrome Clutter:** Delete floating fake timecodes, useless corner watermarks, or generic decorative badges.
- [ ] **Zero Blank Stretches Across Cuts:** Confirm no empty dark frames between hard cuts (HyperFrames CLI + frame spot-checks).
- [ ] **Zero Clipped Text or Overlapping Subtitles:** Verify right/bottom safe zones on `1080x1920` vertical Reels (`captions-overlay` + right-icon margin `x=489` where applicable).
- [ ] **Zero Unverified Props / Durations:** Match `Sequence` duration / GSAP timeline markers to the exact natural frame count of every installed `Remocn` / `remotion-elements` component.
- [ ] **Never Self-Certify Without Visual Inspection:** Render beat-cut contact strips or stills (e.g. `npx remotion still` or FFmpeg frame sheet + `motionmaxxing` G0–G5 checks / `SageCut` frame QA) and inspect directly via `read_file` before delivering the `.mp4`.

---

## 5. One-Line Companion Skills Install Pack

Run these in any project workspace (covered automatically by `python scripts/check_setup.py --print-motion-install`):

```bash
# Official Remotion Skills (14 skills incl. remotion-elements)
npx --yes skills add remotion-dev/skills --skill "*" -a antigravity -y --copy

# Official HyperFrames Skills (core, cli, registry, reverse-any-video, media-use...)
npx --yes skills add heygen-com/hyperframes --skill "*" -a antigravity -y --copy

# Remocn (MIT component registry for Remotion)
npx --yes skills add Remocn/remocn --skill remocn -a antigravity -y --copy

# MotionMaxxing (Apache-2.0 anti-slop curves, 4,288 measured moves & render QA gates)
npx --yes skills add Tejashmakwana/motionmaxxing --skill motionmaxxing -a antigravity -y --copy

# LottieFiles Universal Motion Design Principles (MIT)
npx --yes skills add LottieFiles/motion-design-skill --skill motion-design -a antigravity -y --copy

# Official GreenSock GSAP Skills (MIT: core, timeline, plugins)
npx --yes skills add greensock/gsap-skills --skill gsap-core --skill gsap-timeline --skill gsap-plugins -a antigravity -y --copy
```
*(Swap `-a antigravity` for `-a claude-code`, `-a cursor`, or omit `-a` for interactive agent selection.)*
