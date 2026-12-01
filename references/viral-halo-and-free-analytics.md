# Viral "Halo" Content & 100% Free Video Analytics Playbook (`v2.6.0`)

Why promo-only accounts stall — and the complete, **zero-subscription ($0/month)** analytics, outlier discovery, pre-flight scoring, and viral production engine for `@Eva` (Instagram Reels, TikTok, YouTube Shorts).

---

## 1. The 70/30 Viral Funnel Strategy ("Halo Content" -> Profile Visits -> Pinned Promo Reels)

Posting only promotional / keyword-CTA Reels (*"commenta promo"*, *"scarica questa app"*) triggers **ad-blindness** on cold feeds: viewers swipe faster (`Skip Rate > 35%`) and almost never DM-share an ad to friends (`Sends/Reach < 0.3%`), capping organic reach.

Top-performing creator accounts invert the ratio:
- **70–80% Pure Viral "Halo" Reels (Zero Promo, Zero Sales CTA):** High-curiosity true tech/AI stories, autonomous AI experiments, counterintuitive breakdowns, or rapid tests. Goal: explode in Explore/FYP via **DM Shares + Completion + Debate Comments** -> flood `@Eva`'s profile with hyper-targeted AI/tech visitors.
- **20–30% Conversion / Promo Reels (Pinned at Top of Grid):** Reels like `Reel 11 / 12 / 13 / 14` (`commenta «PROMO»` / `scrivi «PROMO» in DM`) convert the cold traffic arriving from the viral Halo videos.

---

## 2. 2025/2026 Algorithmic Benchmarks (Instagram Reels, Trial Reels, TikTok & Shorts)

Synthesized from Adam Mosseri disclosures, Reddit (`r/InstagramMarketing`), Metricool studies, and top strategist frameworks (**Kallaway, Jenny Hoyos, Paddy Galloway, Devin Jatho**):

| Metric | Viral / Breakout Tier | Healthy / Average | Dead / Stall Zone | Engineering Lever |
| --- | --- | --- | --- | --- |
| **3-Second Skip Rate (Cold / Trial Reel)** | **`< 15% – 20%`** (`>80%` VVSA) | `20% – 30%` | `> 40%` | **Kallaway 3-Step Hook** (`<= 2.8s` spoken + separate `<= 6`-word Frame-1 text + immediate visual stun; zero greetings/preambles) |
| **Sends Per Reach (DM Shares — #1 Cold Signal)** | **`> 1.0% – 4.0%`** | `0.3% – 0.8%` | `< 0.2%` | **The "Send Test":** include one jaw-dropping ironic twist or documentary receipt viewers forward to a friend (*"Assurdo, guarda questo"*) |
| **Likes Per Reach (Cold Trial Reel)** | **`> 8.0%`** (IG Trial) / **`> 3.0%`** (YT Shorts) | `3% – 5%` | `< 2%` | Authentic human storytelling + zero salesy tone |
| **Watch Time / Completion Rate** | **`>= 85% – 110%`** (rewatch loop) | `50% – 70%` | `< 30%` (Trial dies at 200–900 views) | **24–36s sweet spot** + **Paddy Galloway 2-Second Rule** (visual cut/zoom/card/highlighter every `1.8–2.5s`) + **Seamless Loop Echo** (last line echoes a key noun from frame 1) |
| **Comment Velocity** | Organic debate split | Passive compliments | Zero comments | Close on a genuine polarising question (*"Secondo te andrebbe bloccata o è già troppo tardi?"*) rather than *"Commenta X"* |

### The 4 Proven Creative Laws for Viral Halo Reels
1. **Kallaway 3-Step Hook (`0.0–2.8s`):** Context Lean + Micro-Tension Paradox + Visual Stun at Frame 1 (never a static face talking for 4 seconds).
2. **Jenny Hoyos Bookend Rule:** Write the **first line** and the **final twist/question** first; delete every middle sentence that does not bridge them.
3. **Devin Jatho Documentary Receipts & Retention Editing:** Turn abstract facts into crisp on-screen receipts — **official report paper zoom with sweeping yellow highlighter**, live typed prompt chat windows, scrolling terminal scans, and synchronized tactile micro-SFX (`whoosh`, `typing`, `alert_ping`, `highlighter_sweep`, `sub_pop`).
4. **Profile Halo Pull (Zero Ad Vibe):** Never say *"link in bio"* or *"commenta promo"*. Use a clean, subtle closing tag (`Altri casi reali AI sul profilo ->`) or pure loop + debate so viewers click the profile voluntarily.

---

## 3. 100% FREE Zero-Subscription Video Analytics & Outlier Stack (Replacing Paid *Grow Now* / *Virlo* / *Sandcastles*)

You do **NOT** need paid monthly apps (*Grow Now*, *Virlo*, *Sandcastles*, *1of10*) to run rigorous outlier research and pre-flight scoring. Use this **$0 stack**:

### A. Automated Local Outlier & Pre-Flight Tools (Bundled in This Skill — `$0`)
1. **Multi-Channel Outlier Scanner (`scripts/find_viral_outliers.py`):**
   - Scans 10–15 direct + adjacent channels via `yt-dlp` and ranks videos by **`views / channel_median`** (`>= 2.5x`), eliminating raw-view vanity bias.
   - *PowerShell tip:* always quote `@handles` (`'@Futurepedia_io' '@NetworkChuck' '@veritasium' '@Mrwhosetheboss' '@CleoAbram' '@jakidale' '@geopop' '@mreflow'`).
   - Extract verbatim `0–3.5s` hooks + `like_rate_pct` + `comment_rate_pct` via `yt-dlp --dump-single-json --write-auto-subs --sub-format json3`.
2. **Local Free "Grow Now" Viral Pre-Flight Scorer (`scripts/viral_preflight.py`):**
   - Scores any Italian or English script (`0–100`) BEFORE spending credits or rendering:
     - `Hook & 3s Skip Gate (25)`
     - `Send Test & Debate Virality (25)` (enforces zero-promo purity in `--mode halo`)
     - `Retention & 2s Pattern-Interrupt Pacing (20)`
     - `Loop Cohesion & Profile Halo (15)`
     - `Human Spoken Copy / Zero AI-Slop (15)`
   - Target **`>= 85/100 (VIRAL READY)`** + `ig-human/humanize.py --report` (`0` artefacts, `0` structural tells) before launching Flow/Remotion.
3. **Companion Workspace Skills (`$0`):**
   - `ig-viral/swipe.py` (ranks collected IG/TikTok/YT hooks by outlier multiple & classifies against 26 formulas)
   - `ig-reel/hookscore.py` & `beats.py`
   - `ig-human/humanize.py` & `detect.py`

### B. Best 100% Free Web & Browser Analytics Utilities (`$0`, No Subscription Required)
| Tool | Platform | Free Capability (Zero Subscription) | Best Use |
| --- | --- | --- | --- |
| **TikTok Creative Center** | TikTok (Official) | 100% free: regional trending videos, hashtags, breakout songs & top hooks by niche (`Italy` / `Global`) | Weekly audio & topic pulse |
| **SortFeed** (Chrome Extension) | TikTok & Instagram | Free tier sorts recent 25 posts of any public creator by **Views, Likes, Comments & Outlier Score** + CSV export | Spotting IG/TikTok account outliers manually in 10 seconds |
| **ViewStats** (Free Web) | YouTube / Shorts | Public channel leaderboards, outlier velocity & breakout tracking | Cross-checking topic momentum across 2–3 independent channels |
| **TimeToTok** & **Sup.co** | TikTok | Paste any public handle (zero login) -> last 30 videos, median views, engagement rate & Excel export | Computing true TikTok channel medians |
| **Kabo.sh / Postmixr** (Free Tier) | TikTok / Reels | Paste public video URL for quick hook & retention breakdown | Second opinion on competitor hooks |
| **Native Instagram Insights + Trial Reels** | Instagram | Test Halo Reels on cold non-followers first; check **3-sec Skip Rate (`<20%`)**, **Sends/Reach (`>1%`)**, **Likes/Reach (`>8%`)** before pushing to main grid | Real-world A/B validation |

### C. Open-Source / Optional MCP Analytics Ecosystem (For Future Expansion)
- `harshmaur/tiktok-scraper` (Apify MCP), `io.github.FastSocialCo/instagram-data-mcp` (read-only public IG Reels/comments MCP), `rugvedp/Trends-MCP` (weekly IG/TikTok/YT trend FastMCP), `instagram-video-analyzer-mcp` (scene-by-scene retention breakdown). *(Always read public data only; never automate logins or mass-scrape logged-in accounts.)*

---

## 4. Empirical Outlier Proof (525-Short Study Findings)

Across **525 Shorts on 15 tech/AI/science/Italian channels** (`73` outliers `>= 2.5x`), the highest-performing **non-promotional AI Halo archetypes** were:
1. **True AI Cyber/Safety Paradox Story** (e.g., `@NetworkChuck` *"they stole Claude's brain / GTG-1002"* — **`6.21x` median, `820k` views, `3.42%` like rate**): *"Most safety-obsessed AI tricked by a simple lie -> official report yellow-highlighter receipt -> debate question"*. Highest AI-niche alignment for driving qualified profile visits to `@Eva`'s pinned promo Reels.
2. **Offline / Impossible Local AI Demo** (e.g., `@NetworkChuck` *"Gemma 4 on iPhone in Airplane Mode"* — **`6.89x` median, `910k` views, `4.63%` like rate, `0.103%` comment rate**): Huge save rate + tech curiosity.
3. **Head-to-Head AI Benchmark Experiment** (e.g., `@Mrwhosetheboss` *"Which AI is smartest?"* — **`5.7x` median, `43.8M` views**): Massive comment tribe warfare (*ChatGPT vs Claude vs Gemini*).
4. **Ego / Logic Challenge** (e.g., `@veritasium` *"Google Interview Question Everyone Gets Wrong"* — **`7.43x` median, `13.4M` views, `8,800` comments**): Insane DM send rate (*"vediamo se ci arrivi tu"*).

**Validation Rule (Reddit/YouTube Consensus):** Never clone a one-off fluke blindly — verify the **structural format** (Paradox Hook -> Simple Twist -> Official Paper Highlighter Receipt -> Debate Loop) works across multiple channels, then adapt 100% into `@Eva`'s authentic Italian voice and visual brand.
