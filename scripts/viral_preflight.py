#!/usr/bin/env python3
"""
viral_preflight.py — 100% FREE local "Grow Now" alternative for reel-avatar-cloner.

Pre-flight viral Readiness Scorer (0-100) for Instagram Reels, TikTok, and YouTube Shorts
grounded in 2025/2026 platform distribution mechanics (Skip Rate < 15-20%, Sends/Reach > 1%,
Likes/Reach > 8%, Paddy Galloway 2s pattern-interrupt rule, Kallaway 3-step hook, seamless loop).

Supports BOTH Italian and English scripts, and two strategic modes:
  - --mode halo  : Pure non-promotional viral magnet (zero sales pitch, maximizes DM shares + profile visits)
  - --mode promo : Conversion / Lead-magnet Reel (curiosity-gap keyword CTA, zero brand spoiler)

Usage:
  python viral_preflight.py --script script.txt --on-screen "L'HANNO INGANNATA CON UNA BUGIA" --mode halo --target 32
  python viral_preflight.py --script script.txt --mode halo --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

WORD_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9€$%'’-]+")
NUM_RE = re.compile(r"(?:\b\d[\d.,]*\s*(?:%|x|k|m|milioni|mila|euro|€|\$|secondi|minuti|ore|giorni|mesi|anni|aziende|banche|decisioni)?\b|\b(?:zero|due|tre|quattro|cinque|sei|sette|otto|nove|dieci|venti|trenta|cento|mille|milione|milioni|ottanta|novanta)\b)", re.IGNORECASE)

WEAK_OPENERS = [
    "ciao", "salve", "buongiorno", "ragazzi", "in questo video", "oggi vi", "oggi ti",
    "nel video di oggi", "benvenuti", "allora", "praticamente", "onestamente",
    "hey", "hi ", "hello", "welcome", "in this video", "today i", "stop scrolling",
    "non scrollare", "fermati un attimo",
]

PARADOX_STAKES_IT_EN = {
    "bugia", "mentito", "mentirle", "ingannata", "ingannato", "hacker", "hackerato",
    "violato", "violata", "autonomo", "autonoma", "segreto", "nessuno", "sbagliano",
    "sbaglia", "assurdo", "assurda", "rischio", "pericolo", "bloccata", "bloccato",
    "gratis", "zero", "rubato", "rubati", "errore", "trappola", "follia", "pazzesco",
    "sicura", "sicurezza", "vietato", "nascosto", "umano", "umane", "banche", "governi",
    "lied", "hacked", "stole", "stolen", "wrong", "mistake", "secret", "nobody", "banned",
    "terrifying", "autonomous", "weaponized", "danger", "free", "trap",
}

PROMO_TRIGGERS = [
    r"\blink in bio\b",
    r"\bcommenta\s+[\"«']?\w+",
    r"\bscrivi\s+[\"«']?promo",
    r"\bscarica\s+(?:subito|ora)\b",
    r"\bacquista\b",
    r"\bofferta\b",
    r"\bsconto\b",
    r"\bsponsor\b",
]

SHARE_TRIGGERS = [
    r"\bsolo\s+(?:con|perché|dicendole|mentendole)\b",
    r"\bsenza\s+(?:nessun|alcun|toccare|scrivere)\b",
    r"\b80\b|\b90\b|\b30\b|\b16\s+milioni\b|\b4\b|\b6\b",
    r"\breport\s+ufficiale\b|\bdocumento\s+ufficiale\b|\bha\s+ammesso\b|\bconfermato\b",
    r"\bnon\s+è\s+fantascienza\b|\bè\s+successo\s+davvero\b|\bappena\s+successo\b",
    r"\bin\s+tempo\s+reale\b|\bmigliaia\s+di\s+richieste\b",
    r"\blied\s+to\s+it\b|\bno\s+fancy\s+exploit\b|\bwithout\s+a\s+human\b",
]

DEBATE_CLOSERS = [
    r"\?",
    r"\bsecondo\s+te\b",
    r"\btu\s+(?:che|cosa|quale|faresti|pensi)\b",
    r"\bfammelo\s+sapere\b|\bdimmi\b|\bscrivilo\b",
    r"\bè\s+troppo\s+tardi\b|\bandrebbe\s+bloccata\b|\bti\s+fideresti\b",
    r"\bwhat\s+do\s+you\s+think\b|\btoo\s+late\b|\bwould\s+you\b",
]

AI_SLOP_PATTERNS = [
    (r"—", "Em-dash (—) detected: replace with comma, colon, or period for spoken rhythm."),
    (r"\bdove\s+rompe\b", "English calque 'dove rompe' ('where it breaks'): use natural Italian."),
    (r"\bpassa\s+tutto\s+da\s+solo\b", "English calque 'passa tutto da solo': use 'torna tutto a funzionare'."),
    (r"\bla\s+parte\s+folle\??\b", "Overused AI calque 'la parte folle?': use 'la cosa assurda è che...'."),
    (r"\bnon\s+è\s+[^,.!?]{2,35},\s+è\s+", "Classic AI tell 'non è X, è Y': rewrite directly."),
    (r"\bsblocca\s+il\s+(?:tuo\s+)?potenziale\b", "Generic AI marketing cliché."),
    (r"\bnel\s+panorama\s+attuale\b|\bin\s+un\s+mondo\s+sempre\s+più\b", "Robotic essay intro cliché."),
]

STOPWORDS = {
    "il", "lo", "la", "i", "gli", "le", "un", "uno", "una", "di", "a", "da", "in", "con", "su",
    "per", "tra", "fra", "che", "chi", "cui", "non", "ma", "però", "se", "o", "e", "ed", "è",
    "sono", "ha", "hanno", "del", "della", "dei", "delle", "al", "alla", "nel", "nella", "sul",
    "sulla", "questo", "questa", "quello", "quella", "come", "più", "solo", "anche", "già", "ora",
    "the", "a", "an", "and", "or", "but", "of", "to", "in", "on", "for", "with", "that", "this",
    "is", "are", "was", "were", "it", "they", "you", "your", "just", "not", "no",
}


def tokenize(text: str) -> list[str]:
    return WORD_RE.findall(text)


def content_words(text: str) -> set[str]:
    return {w.lower() for w in tokenize(text) if len(w) >= 4 and w.lower() not in STOPWORDS}


def split_beats(raw: str, wps: float) -> list[str]:
    beats: list[str] = []
    for line in [l.strip() for l in raw.splitlines() if l.strip()]:
        if line.startswith("#") or line.startswith("["):
            continue
        if len(tokenize(line)) / wps <= 4.2:
            beats.append(line)
        else:
            parts = [p.strip() for p in re.findall(r"[^.!?]+[.!?]*", line) if p.strip()]
            beats.extend(parts or [line])
    return beats


def score_script(
    raw_script: str,
    on_screen_hook: str = "",
    mode: str = "halo",
    wpm: int = 165,
    target_s: float = 32.0,
) -> dict:
    wps = wpm / 60.0
    beats = split_beats(raw_script, wps)
    if not beats:
        raise ValueError("Empty script.")

    full_text = " ".join(beats)
    total_words = len(tokenize(full_text))
    est_dur = round(total_words / wps, 1)

    flags: list[str] = []
    wins: list[str] = []

    # 1. HOOK & 3-SECOND SKIP-RATE SCORE (0-25)
    hook_line = beats[0]
    hook_words = tokenize(hook_line)
    hook_dur = round(len(hook_words) / wps, 2)
    hook_pts = 0.0

    # Length <= 3.0s (ideal 1.4 - 2.9s -> 6-14 words)
    if hook_dur <= 3.1:
        hook_pts += 7.0
        wins.append(f"Hook lands cleanly in {hook_dur:.1f}s ({len(hook_words)} words, <= 3.0s skip gate)")
    elif hook_dur <= 3.8:
        hook_pts += 4.0
        flags.append(f"Hook takes {hook_dur:.1f}s (slightly past 3.0s skip window — tighten by 2-3 words).")
    else:
        flags.append(f"Hook is too long ({hook_dur:.1f}s) — high 3-second skip rate risk.")

    # Weak opener check
    hl_low = hook_line.lower().strip()
    weak_hit = next((w for w in WEAK_OPENERS if hl_low.startswith(w)), None)
    if weak_hit:
        flags.append(f"Weak opener detected ('{weak_hit}'): cut preamble and open straight on tension.")
    else:
        hook_pts += 5.0

    # Stakes / paradox / concrete numbers in first 2 beats (0-5s)
    opening_5s = " ".join(beats[:2])
    open_tokens = {w.lower() for w in tokenize(opening_5s)}
    stakes_hits = open_tokens & PARADOX_STAKES_IT_EN
    num_hits = NUM_RE.findall(opening_5s)
    if len(stakes_hits) >= 2:
        hook_pts += 6.0
        wins.append(f"Strong paradox/stakes in first 5s: {', '.join(sorted(stakes_hits)[:4])}")
    elif stakes_hits:
        hook_pts += 3.5
    else:
        flags.append("Low tension in first 5s: add an unexpected contrast, mistake, or concrete risk.")

    if num_hits:
        hook_pts += 3.0
    else:
        flags.append("No concrete number in opening 5s (numbers outperform adjectives on cold feeds).")

    # Separate on-screen hook (frame 1, <= 6 words)
    if on_screen_hook.strip():
        os_words = tokenize(on_screen_hook)
        if 2 <= len(os_words) <= 6:
            hook_pts += 4.0
            wins.append(f"On-screen Frame-1 hook is punchy ({len(os_words)} words <= 6)")
        else:
            hook_pts += 1.5
            flags.append(f"On-screen hook has {len(os_words)} words — keep <= 6 words for 1s muted glance.")
    else:
        hook_pts += 1.0
        flags.append("No separate --on-screen hook supplied (written separately from spoken line).")

    hook_pts = min(25.0, hook_pts)

    # 2. SEND-TO-FRIEND ("SEND TEST") & DEBATE VIRALITY (0-25)
    send_pts = 0.0
    promo_hits = [pat for pat in PROMO_TRIGGERS if re.search(pat, full_text, re.IGNORECASE)]
    if mode == "halo":
        if not promo_hits:
            send_pts += 9.0
            wins.append("100% Zero-Promo Halo purity (avoids ad-blindness skip & unlocks cold DM shares)")
        else:
            flags.append(f"Halo mode violated: promotional CTA detected ({len(promo_hits)} hit(s)). Remove sales pitch!")
    else:
        send_pts += 7.0

    share_hits = sum(1 for pat in SHARE_TRIGGERS if re.search(pat, full_text, re.IGNORECASE))
    if share_hits >= 3:
        send_pts += 10.0
        wins.append(f"High 'Send-to-Friend' receipt density ({share_hits} concrete proof/twist signals)")
    elif share_hits >= 1:
        send_pts += 6.0
        flags.append("Moderate shareability — add one more concrete receipt/number or unexpected 'how' twist.")
    else:
        flags.append("Low DM shareability: viewers have no jaw-drop fact to forward to a friend.")

    closing_text = " ".join(beats[-2:])
    debate_hits = sum(1 for pat in DEBATE_CLOSERS if re.search(pat, closing_text, re.IGNORECASE))
    if debate_hits >= 2:
        send_pts += 6.0
        wins.append("Strong organic comment/debate trigger at close")
    elif debate_hits == 1:
        send_pts += 4.0
    else:
        flags.append("Weak comment trigger at the end: close with a genuine debate split or sharp question.")

    send_pts = min(25.0, send_pts)

    # 3. RETENTION & 2-SECOND PATTERN-INTERRUPT PACING (0-20)
    ret_pts = 0.0
    beat_rows = []
    clock = 0.0
    long_beats = 0
    abstract_streak = 0
    max_abstract_streak = 0
    for idx, b in enumerate(beats, 1):
        bw = len(tokenize(b))
        bd = round(bw / wps, 2)
        conc = len(NUM_RE.findall(b)) + len(re.findall(r"(?<!^)\b[A-Z][a-z]{2,}\b", b))
        bflags = []
        if bd > 4.0:
            long_beats += 1
            bflags.append(f"beat {bd:.1f}s > 4.0s (add visual cut)")
        if conc == 0:
            abstract_streak += 1
            max_abstract_streak = max(max_abstract_streak, abstract_streak)
        else:
            abstract_streak = 0
        beat_rows.append({"n": idx, "start": round(clock, 1), "dur": bd, "words": bw, "concrete": conc, "text": b, "flags": bflags})
        clock += bd

    if long_beats == 0:
        ret_pts += 8.0
        wins.append(f"Tight beat rhythm: all {len(beats)} beats <= 4.0s (ideal for 2s pattern interrupts)")
    elif long_beats == 1:
        ret_pts += 5.0
        flags.append("1 beat exceeds 4.0s — split visually with a graphic/zoom cut.")
    else:
        ret_pts += 2.0
        flags.append(f"{long_beats} beats exceed 4.0s — viewers drop off on static stretches.")

    if max_abstract_streak < 3:
        ret_pts += 6.0
    else:
        ret_pts += 2.0
        flags.append(f"{max_abstract_streak} consecutive abstract beats without concrete numbers/names.")

    # Duration sweet spot (22-38s for max completion rate)
    if 22.0 <= est_dur <= 38.0:
        ret_pts += 6.0
        wins.append(f"Optimal viral completion duration: ~{est_dur:.1f}s (target {target_s:.0f}s)")
    elif 16.0 <= est_dur <= 48.0:
        ret_pts += 4.0
    else:
        ret_pts += 1.5
        flags.append(f"Duration ~{est_dur:.1f}s is outside the 22-38s viral completion sweet spot.")

    ret_pts = min(20.0, ret_pts)

    # 4. LOOP COHESION & PROFILE HALO PULL (0-15)
    loop_pts = 0.0
    first_cw = content_words(" ".join(beats[:2]))
    last_cw = content_words(" ".join(beats[-2:]))
    overlap = first_cw & last_cw
    if overlap:
        loop_pts += 10.0
        wins.append(f"Seamless rewatch loop echo detected ({', '.join(sorted(overlap)[:3])})")
    else:
        loop_pts += 4.0
        flags.append("No loop word echo between closing line and opening hook — echo 1 key concept for rewatches.")

    # Bonus for high concrete-fact ratio across entire video (keeps cold viewers clicking profile)
    concrete_beats = sum(1 for r in beat_rows if r["concrete"] > 0)
    if concrete_beats / max(1, len(beat_rows)) >= 0.5:
        loop_pts += 5.0
    else:
        loop_pts += 2.5

    loop_pts = min(15.0, loop_pts)

    # 5. HUMAN SPOKEN ITALIAN / DE-AI CHECK (0-15)
    human_pts = 15.0
    slop_hits = []
    for pat, msg in AI_SLOP_PATTERNS:
        if re.search(pat, full_text, re.IGNORECASE):
            slop_hits.append(msg)
            human_pts -= 4.0
            flags.append(f"AI-Slop tell: {msg}")
    human_pts = max(0.0, human_pts)
    if not slop_hits:
        wins.append("Zero AI-slop tells or English calques detected")

    total_score = round(hook_pts + send_pts + ret_pts + loop_pts + human_pts, 1)
    if total_score >= 85:
        verdict = "VIRAL READY (Trial Reel Green Light)"
    elif total_score >= 70:
        verdict = "SOLID (Tighten flagged beats before rendering)"
    else:
        verdict = "NEEDS REWRITE (High skip risk on cold feeds)"

    return {
        "score": total_score,
        "verdict": verdict,
        "mode": mode,
        "est_duration_s": est_dur,
        "total_words": total_words,
        "breakdown": {
            "hook_skip_gate_25": round(hook_pts, 1),
            "send_debate_25": round(send_pts, 1),
            "retention_pacing_20": round(ret_pts, 1),
            "loop_halo_15": round(loop_pts, 1),
            "human_italian_15": round(human_pts, 1),
        },
        "benchmarks_2026": {
            "target_3s_skip_rate": "< 15-20% (>80% VVSA)",
            "target_sends_per_reach": "> 1.0% (viral breakout trigger)",
            "target_likes_per_reach": "> 8.0% (cold Trial Reel green light)",
            "target_pattern_interrupt": "Every 1.8 - 2.5s",
        },
        "wins": wins,
        "flags": flags,
        "beats": beat_rows,
    }


def main() -> None:
    p = argparse.ArgumentParser(description="100% Free Local 'Grow Now' Viral Pre-Flight Scorer (0-100)")
    p.add_argument("--script", required=True, help="Path to script text file (one beat per line)")
    p.add_argument("--on-screen", default="", help="Frame-1 on-screen text hook (<= 6 words)")
    p.add_argument("--mode", choices=["halo", "promo"], default="halo", help="halo = zero-promo viral magnet; promo = conversion CTA")
    p.add_argument("--wpm", type=int, default=165, help="Spoken words per minute (default 165 for brisk Italian Reels)")
    p.add_argument("--target", type=float, default=32.0, help="Target duration in seconds (default 32)")
    p.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    args = p.parse_args()

    raw = Path(args.script).read_text(encoding="utf-8")
    res = score_script(raw, on_screen_hook=args.on_screen, mode=args.mode, wpm=args.wpm, target_s=args.target)

    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return

    print(f"\nVIRAL PRE-FLIGHT AUDIT ({args.mode.upper()} MODE) — {res['score']:.1f}/100  [{res['verdict']}]")
    print("=" * 76)
    b = res["breakdown"]
    print(f"  1. Hook & 3s Skip Gate : {b['hook_skip_gate_25']:4.1f} / 25")
    print(f"  2. Send Test & Debate  : {b['send_debate_25']:4.1f} / 25")
    print(f"  3. Retention & Pacing  : {b['retention_pacing_20']:4.1f} / 20  (~{res['est_duration_s']}s, {res['total_words']} words)")
    print(f"  4. Loop & Profile Halo : {b['loop_halo_15']:4.1f} / 15")
    print(f"  5. Human Spoken Copy   : {b['human_italian_15']:4.1f} / 15")
    print("-" * 76)
    print("WINS:")
    for w in res["wins"]:
        print(f"  [+] {w}")
    if res["flags"]:
        print("FIXES:")
        for f in res["flags"]:
            print(f"  [!] {f}")
    print("-" * 76)
    print("TIMED BEATS:")
    for r in res["beats"]:
        fl = f"  <-- {', '.join(r['flags'])}" if r["flags"] else ""
        print(f"  {r['n']:2d}. {r['start']:4.1f}s ({r['dur']:3.1f}s) | {r['text']}{fl}")
    print()


if __name__ == "__main__":
    main()
