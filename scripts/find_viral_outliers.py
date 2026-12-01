#!/usr/bin/env python3
"""
Viral Outlier Scanner (yt-dlp channel-median multiplier finder) for reel-avatar-cloner.

Finds genuinely high-performing short-form videos (YouTube Shorts / Instagram / TikTok feeds
supported by yt-dlp) by ranking each clip by its outlier multiplier:

    multiplier = views / median_views_of_channel

Why this beats raw view counts: a 30k-view Short on a 2k-median channel (15x outlier) proves
the hook/format carried the distribution independently of subscriber count, making it ideal
for 1:1 cloning with @Eva.

Examples:
    python find_viral_outliers.py --channels @Futurepedia_io @fireship @MattWolfe --min-mult 2.5 --max-dur 45
    python find_viral_outliers.py --channels @Futurepedia_io --keywords "claude,ai,code,agent" --limit 30 --json-out outliers.json
"""

from __future__ import annotations

import argparse
import json
import shutil
import statistics
import subprocess
import sys
from pathlib import Path


def _ytdlp_cmd() -> list[str]:
    exe = shutil.which("yt-dlp")
    return [exe] if exe else [sys.executable, "-m", "yt_dlp"]


def _normalize_channel_url(ch: str) -> str:
    ch = ch.strip()
    if ch.startswith("http://") or ch.startswith("https://"):
        return ch
    if not ch.startswith("@"):
        ch = f"@{ch}"
    return f"https://www.youtube.com/{ch}/shorts"


def scan_channel(
    channel: str,
    limit: int = 25,
    min_mult: float = 2.0,
    max_dur: float = 55.0,
    min_views: int = 5000,
    keywords: list[str] | None = None,
) -> list[dict]:
    url = _normalize_channel_url(channel)
    cmd = _ytdlp_cmd() + [
        "--flat-playlist",
        "--dump-single-json",
        "--playlist-end",
        str(limit),
        url,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0 or not proc.stdout.strip():
        print(f"[warn] Could not fetch {channel}: {proc.stderr.strip()[:160]}", file=sys.stderr)
        return []

    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        print(f"[warn] Invalid JSON returned for {channel}", file=sys.stderr)
        return []

    entries = data.get("entries") or []
    views_list = [e.get("view_count") for e in entries if isinstance(e.get("view_count"), (int, float)) and e["view_count"] > 0]
    if len(views_list) < 3:
        return []

    median_views = statistics.median(views_list)
    kw_lower = [k.strip().lower() for k in (keywords or []) if k.strip()]

    results: list[dict] = []
    for e in entries:
        vc = e.get("view_count")
        if not isinstance(vc, (int, float)) or vc < min_views:
            continue
        dur = e.get("duration")
        if isinstance(dur, (int, float)) and dur > max_dur:
            continue
        mult = vc / max(median_views, 1.0)
        if mult < min_mult:
            continue
        title = (e.get("title") or "").strip()
        if kw_lower and not any(k in title.lower() for k in kw_lower):
            continue
        vid_id = e.get("id") or ""
        video_url = e.get("url") or (f"https://www.youtube.com/shorts/{vid_id}" if vid_id else "")
        if video_url and not video_url.startswith("http"):
            video_url = f"https://www.youtube.com/shorts/{video_url}"
        results.append(
            {
                "channel": channel,
                "id": vid_id,
                "title": title,
                "views": int(vc),
                "channel_median": int(median_views),
                "multiplier": round(mult, 2),
                "duration": dur,
                "url": video_url,
            }
        )
    return results


def main() -> None:
    p = argparse.ArgumentParser(description="Find viral short-form outlier videos ranked by views / channel_median")
    p.add_argument(
        "--channels",
        nargs="+",
        required=True,
        help="YouTube @handles or playlist/shorts URLs (e.g. @Futurepedia_io @fireship @MattWolfe)",
    )
    p.add_argument("--limit", type=int, default=25, help="Recent Shorts to inspect per channel (default 25)")
    p.add_argument("--min-mult", type=float, default=2.0, help="Minimum views/median multiplier (default 2.0)")
    p.add_argument("--max-dur", type=float, default=55.0, help="Maximum duration in seconds (default 55)")
    p.add_argument("--min-views", type=int, default=5000, help="Minimum view count filter (default 5000)")
    p.add_argument("--keywords", default="", help="Optional comma-separated title keywords filter (OR match)")
    p.add_argument("--top", type=int, default=15, help="Max top outliers to print (default 15)")
    p.add_argument("--json-out", default="", help="Optional path to save ranked JSON results")
    args = p.parse_args()

    kws = [k for k in args.keywords.split(",") if k.strip()] if args.keywords else []
    all_outliers: list[dict] = []
    for ch in args.channels:
        print(f"Scanning {ch} (last {args.limit} shorts)...", file=sys.stderr)
        all_outliers.extend(
            scan_channel(
                ch,
                limit=args.limit,
                min_mult=args.min_mult,
                max_dur=args.max_dur,
                min_views=args.min_views,
                keywords=kws,
            )
        )

    all_outliers.sort(key=lambda r: r["multiplier"], reverse=True)
    top_rows = all_outliers[: args.top]

    if not top_rows:
        print("No outliers matched the given filters.")
    else:
        print(f"\nFound {len(all_outliers)} outliers (showing top {len(top_rows)}):\n")
        for i, r in enumerate(top_rows, 1):
            dur_s = f"{int(r['duration'])}s" if isinstance(r["duration"], (int, float)) else "?"
            print(
                f"{i:2d}. [{r['multiplier']:5.1f}x] {r['views']:>9,} views (med {r['channel_median']:>8,}) | "
                f"{dur_s:>4s} | {r['channel']} — {r['title']}\n    {r['url']}"
            )

    if args.json_out:
        out_p = Path(args.json_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(all_outliers, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nSaved {len(all_outliers)} rows -> {out_p}", file=sys.stderr)


if __name__ == "__main__":
    main()
