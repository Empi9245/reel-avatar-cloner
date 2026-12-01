# Zero-Halo B-Roll Text & Logo Removal (`LaMa FP32` + `4-DOF Hybrid`)

Use this playbook **before** authoring any `clean_config.json` for `scripts/reel_cloner.py clean`.

---

## 1. Why Legacy Text Removal Left Halos, Smudges & Double-Text

Four specific failure modes caused contour artifacts when cleaning real smartphone-filmed laptop/desktop B-roll:

1. **Double Dilation Eating Adjacent UI (`temporal_4dof`):** Combining `include_dark_stroke=True` (`7 px`) on top of `target_rx=7..11 px` and `donor_rx=11..14 px` inflated exclusions to `14–18 px` beyond white glyphs, erasing MacBook dark bezels, dock icons, and keyboard F-keys instead of reconstructing them.
2. **Noisy `emoji_boxes` Variance Grab:** Loose temporal variance gates (`std_thresh=18.0`) inside colorful emoji ROIs swept stationary bright blue/cyan screen wallpaper across moving foreground fingers.
3. **Scroll-Mismatch Double-Text Ghosts (`temporal_4dof`):** Tracking 4-DOF affine background flow across a segment where UI content inside a panel scrolls vertically (e.g., dropdown model lists or feature cards) warps text from frame `t±15` onto frame `t`, printing faint duplicate/ghost lines across the panel.
4. **2D OpenCV Telea / Horizontal Scanline Smudges:** Falling back to `cv2.INPAINT_TELEA` or 1D horizontal interpolation across hands, thumbs, keyboards, or textured gradients drags skin tones and dark monitor borders into blurry directional streaks.

---

## 2. Mandatory Mode Decision Matrix

Never run `mode: "telea"` or legacy `mode: "temporal_4dof"` on smartphone-filmed laptop/PC B-roll captions. Pick per segment in `clean_config.json`:

| Segment Visual Characteristics | Required `mode` | How It Works & Why It Wins |
| --- | --- | --- |
| **Primary Default (~95% of segments): Scrolling menus/lists, fingers/hands or pens crossing captions, dark keyboards/docks, static/uniform UI cards, or multi-color emojis (`emoji_boxes`)** | `"lama"` | Runs `build_tight_text_mask` once across `[start_frame..end_frame]`, executes FP32 `Carve/LaMa-ONNX` on a `1:1` padded square crop (`pad_context: 64`, encoder-masked via `in_img * (1 - in_msk)`), matches ring MAD sensor grain, blends with `feather_px: 2`, and stabilizes ONLY pixels whose surrounding unoccluded border stayed static (`static_w <= 0.25`, zero hand/scroll ghosting and zero donor seams). |
| **Strict Exception Only — Huge Bright UI Headline Panning Directly Behind Caption (`e.g. "for everyone"`)** | `"lama_hybrid"` | Tracks 4-DOF partial-affine optical flow inside `track_y` (`donor_margin: 6`, `ring_diff_max: 10.0`, `local_err_scale: 2.5`), equalizes warped frames smoothly via a `(61,61)` local illumination bias field, always runs `lama_full` as base fill, and blends recovered pixels through a Gaussian-feathered `donor_alpha` (`(15,15)`, no binary cutoff) so zero 1px dark hairline seams can form. Never use over UI buttons/cards without occluded text. |
| **App logos, brand names, or input placeholders (`Freebuff`) moving with the laptop screen** | `"tracked_erase"` (`"backend": "lama"`) | Warps the `ref_frame` mask across `[start_frame..end_frame]` via 4-DOF flow and runs LaMa neural fill per frame instead of blurry Telea. |
| **Browser tab strips, bookmarks bars, and URL address bars (`freebuff.com`)** | `"tracked_blur"` | Warps the top bar ROI via 4-DOF flow and applies soft Gaussian redaction (`blur_sigma: 14–26`, `feather_px: 6–8`). |
| **Static rounded-pill overlays replaced pixel-for-pixel by an opaque Italian pill** | `"pill_telea"` / `"telea"` (Flow avatar refs only) | Keep `pill_telea` strictly *inside* the replacement card bounds, and reserve 2D `telea` only for soft clothing/wall cleanup on avatar driving stills sent to Google Flow. |

---

## 3. Mask Geometry Laws (`build_tight_text_mask`)

Even neural LaMa will hallucinate dark metallic outlines or brown/orange edge streaks if **even `1–2 px`** of black TikTok text border or emoji shadow fringe sits outside `text_mask`:

1. **`boxes` Margin `>= 10–14 px`, Zero UI Leakage:** Draw coordinates on `_grid_*.png` so every word, apostrophe, and exclamation mark sits at least `10–14 px` inside `[x1, y1, x2, y2]`—yet split stacked caption lines into two boxes (`[box_line1, box_line2]`) whenever adjacent white native UI text (`"Powerful"`, `"Connect GitHub"`, `"cloud project"`) sits right next to a shorter line so UI text is not swept into `white_core`.
2. **Single `outline_px` Dilation (`11–13 px` over chromatic blur, `10 px` clean dark):** Detect white core at the 65th temporal percentile (`core_mn > white_thresh`, **`145–158`**; use `145–148` when smartphone optics add pinkish/cyan chromatic-aberration glow around glowing letters as proved on `v1_2A_f23`, `152–155` over hands/cards, `158` over bright white panels), close `3x3` white AA pinholes, and apply **one single ellipse dilation** (`outline_px: 11–13` default on B-roll so chromatic rings + MP4 compression halos never survive at `9 px`). Keep **pure `mode: "lama"`** as the primary default; reserve upgraded **`mode: "lama_hybrid"`** (`donor_margin: 6`, `ring_diff_max: 10.0`, `(61,61)` local illumination equalization + `15x15` feathered `donor_alpha` over full-mask `lama_full`) strictly for genuine panning captions directly covering bright readable UI headlines.
3. **Full-Canvas `emoji_boxes` Dilation & Hole Seal:**
   - Accumulate cleaned emoji components onto full-canvas `emo_core` first, apply `MORPH_CLOSE` (`(15, 15)` ellipse) to seal metallic notches (e.g., `🔑`) and gaps, reject border-spanning wallpaper noise (`touches_horiz_span` / `edge_ratio > 0.25`), and dilate **after** assembly on the full canvas (`emoji_dilate_px: 8–10`) so dilated rims are never clipped at the ROI border.
4. **Automatic Interior Hole Sealing (`area <= 600 px`):** `build_tight_text_mask` automatically fills all strictly enclosed background islands (`area <= 600 px`, `x>0, y>0, x+w<W, y+h<H`) created inside letter counters (`a, e, o, d`) or tight inter-line stroke pockets, preventing trapped dark-stroke pixels from anchoring black LaMa speckles (e.g., over blurred skin/hands).
5. **1:1 Crop & Sub-Pixel Guard:** Always run LaMa on square crops (`side >= 512`), dilate downscaled masks by `3x3` before feeding `[0..1]` float inputs masked via `in_img * (1.0 - in_msk)`, and never resize non-uniformly before encoding.
6. **Fast Hands & Brand Redaction Rules:**
   - Set **`"temporal_smooth": false`** whenever a large bright hand/thumb sweeps rapidly across `text_mask` while the surrounding border ring stays relatively static (e.g., `rock-v2` `2D`) — prevents recursive 25% temporal ghost trails on moving fingers.
   - Give **`tracked_erase` (`"backend": "lama"`)** brand boxes **`>= 12 px` padding on all 4 sides** (clipping even `2–3 px` of white logo glyphs causes LaMa to synthesize tiny gibberish text instead of solid flat surface fill).

---

## 4. Local Runtime Setup (`Carve/LaMa-ONNX` FP32 on Windows / AMD RX 6600)

- **Model File:** FP32 `Carve/LaMa-ONNX` (`lama_fp32.onnx`, ~`198.4 MB`), auto-resolved in order:
  1. Explicit `model_path` or env var `REEL_CLONER_LAMA_ONNX`
  2. `~/.cache/reel-avatar-cloner/lama_fp32.onnx` (auto-downloaded if missing)
- **Execution Provider Behavior (`onnxruntime-directml`):**
  - `Carve/LaMa-ONNX` contains Fourier `rfftn` `MatMul` nodes (`/generator/model/model.5/conv1/ffc/convg2g/fu/rttn/MatMul_5`) that return `80070057` (`Parametro non corretto`) under `DmlExecutionProvider` on AMD Radeon RX 6600 (`DirectML`).
  - `LaMaInpainter` runs a fast dummy `512x512` startup probe and automatically falls back cleanly to `CPUExecutionProvider` (`intra_op_num_threads=min(8, os.cpu_count())`, `inter_op_num_threads=1`), averaging **`~2.1–2.3 s` per `512x512` pass** (`finite=True`, FP32 `[0..255]`).
  - Force provider override anytime with `REEL_CLONER_LAMA_PROVIDER=cpu|dml`.
- **Sequential Rule:** Run **one `reel_cloner.py clean` job at a time** sequentially (do not spawn multiple Python LaMa processes concurrently so CPU L3/threads are not starved).

---

## 5. Mandatory Visual QA Gate Before Assembly

Never proceed to `swap-hook` blindly:
1. Always inspect a 1–2 frame PoC mask/output (`v*_f*_lama*.png`) whenever adding a difficult `emoji_boxes` or dense stacked-caption rule, verifying `internal_holes == 0` and zero leaked dark stroke pixels around the contour.
2. After `clean` + `caption`, extract paired mid-frames (`pc_clean.mp4 | pc_it_tiktok.mp4` stacked horizontally at native `720x1280` per side -> `1440x1280`) for **every caption segment** (`2A, 2B, ...`) and open **every single pair** via `read_file`.
3. Confirm all 5 checks per segment:
   - Zero dark halo rings or bright contour outlines around erased letters/emojis.
   - Zero blurred Telea/LaMa finger smudges where hands cross text.
   - Zero scrolling double-text ghosts on scrollable UI panels.
   - Zero leaked brand names (`Freebuff`, `freebuff.com`) in tabs, URL bars, inputs, or logos.
   - Clean, centered Italian replacement typography aligned over the cleaned band.
