#!/usr/bin/env python3
"""
description.py - lint a YouTube video or Shorts description and preview the
first ~150 characters shown above the "...more" button.

Unlike Instagram or TikTok, links in YouTube descriptions ARE clickable - so
your primary URL belongs near the top, above or right after the first line,
with full https:// protocol. YouTube also builds clickable Video Chapters only
when timestamps start at 0:00 / 00:00, ascend strictly, include at least 3
entries, and space every chapter at least 10 seconds apart. Finally, YouTube
renders up to 3 hashtags above the video title (if the title has none) and
ignores or penalizes hashtag walls.

Usage
  python3 description.py desc.txt
  python3 description.py desc.txt --keywords "youtube script,video chapters"
  python3 description.py desc.txt --truncate 150 --json
"""

import argparse
import json
import re
import sys
import textwrap

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

LIMIT = 5000
TRUNCATE = 150
HASHTAG_CAP = 3

HASHTAG_RE = re.compile(r"(?:^|\s)(#[A-Za-z0-9_]+)")
LINK_RE = re.compile(r"https?://\S+", re.IGNORECASE)
BARE_DOMAIN_RE = re.compile(
    r"(?<!@)(?<![:/\w])\b[a-z0-9-]+\.(?:com|co|io|net|org|ai|app|id|dev|me)(?:/\S*)?\b",
    re.IGNORECASE,
)
LINK_IN_BIO_RE = re.compile(r"(?i)\blink in (?:my )?bio\b|\bcek link di bio\b")
CONCRETE_RE = re.compile(
    r"(?:\$\s?\d|(?i:\brp\.?\s?\d)|\b\d[\d.,]*\b|(?<!^)\b[A-Z][a-z]{2,}\b)",
    re.MULTILINE,
)

CHAPTER_LINE_RE = re.compile(
    r"^\s*[\[(]?(\d{1,2}:\d{2}(?::\d{2})?)[\])]?\s*(?:[-–—|:]\s*)?(.*)$"
)

FILLER_TAGS = {
    "#viral", "#fyp", "#explore", "#foryou", "#trending", "#shorts",
    "#youtubeshorts", "#subscribe", "#sub4sub", "#like", "#viralvideo",
}

ASKS = [
    (re.compile(r"(?i)(?<!#)\b(?:download|grab|get|claim|check out|read)\b[^.\n]{0,40}\b(?:https?://|guide|template|checklist|newsletter|kit|link)\b"), "get resource / click link"),
    (re.compile(r"(?i)(?<!#)\b(?:subscribe|langganan)\b"), "subscribe"),
    (re.compile(r"(?i)(?<!#)\b(?:watch next|next video|watch this next|tonton video|lanjut nonton)\b"), "watch next video"),
    (re.compile(r"(?i)(?<!#)\b(?:comment|tell me|drop your|tulis di komentar|komentar)\b"), "comment / answer question"),
    (re.compile(r"(?i)(?<!#)\b(?:join|daftar|gabung)\b[^.\n]{0,30}\b(?:newsletter|community|waitlist|discord|grup|kelas)\b"), "join newsletter / community"),
    (re.compile(r"(?i)(?<!#)\b(?:klik link|cek deskripsi|ambil template)\b"), "click link (ID)"),
]


def parse_timestamp(ts):
    parts = [int(p) for p in ts.split(":")]
    if len(parts) == 2:
        m, s = parts
        if s >= 60:
            return None
        return m * 60 + s
    if len(parts) == 3:
        h, m, s = parts
        if m >= 60 or s >= 60:
            return None
        return h * 3600 + m * 60 + s
    return None


def validate_chapters(text):
    found = []
    for lineno, line in enumerate(text.splitlines(), 1):
        m = CHAPTER_LINE_RE.match(line.strip())
        if not m:
            continue
        raw_ts, label = m.group(1), m.group(2).strip()
        secs = parse_timestamp(raw_ts)
        if secs is not None and label:
            found.append((lineno, raw_ts, secs, label))
    if not found:
        return None, []

    errors = []
    if found[0][2] != 0:
        errors.append(f"first timestamp is {found[0][1]}, must start at 00:00 or 0:00")
    if len(found) < 3:
        errors.append(f"only {len(found)} chapter(s), YouTube requires at least 3")
    for prev, cur in zip(found, found[1:]):
        diff = cur[2] - prev[2]
        if diff <= 0:
            errors.append(f"timestamps not strictly ascending ({prev[1]} -> {cur[1]})")
        elif diff < 10:
            errors.append(f"chapter '{prev[3]}' ({prev[1]} -> {cur[1]}) is {diff}s, minimum is 10s")
    return errors, [{"ts": ts, "seconds": sec, "label": lbl} for _, ts, sec, lbl in found]


def visible_window(text, cut):
    flat = text.strip()
    return flat if len(flat) <= cut else flat[:cut]


def render_box(window, truncated, out=sys.stdout, width=54):
    print("\n  WHAT VIEWERS SEE BEFORE \"...more\"", file=out)
    print("  +" + "-" * (width + 2) + "+", file=out)
    lines = []
    for raw in window.split("\n"):
        lines.extend(textwrap.wrap(raw, width) or [""])
    for line in lines[:8]:
        print(f"  | {line:<{width}} |", file=out)
    tail = "...more" if truncated else "(whole description fits)"
    print("  +" + "-" * (width + 2 - len(tail) - 2) + f" {tail} " + "+", file=out)


def analyse(text, cut=TRUNCATE, keywords=None, is_short=False):
    stripped = text.strip()
    chars = len(stripped)
    lines = stripped.split("\n") if stripped else []
    first_line = lines[0].strip() if lines else ""
    window = visible_window(stripped, cut)
    truncated = chars > cut

    links = LINK_RE.findall(stripped)
    bare_domains = [d for d in BARE_DOMAIN_RE.findall(stripped) if not any(d in u for u in links)]
    tags = HASHTAG_RE.findall(stripped)
    filler = [t for t in tags if t.lower() in FILLER_TAGS]
    asks = [name for pat, name in ASKS if pat.search(stripped)]
    keywords = [k.strip() for k in (keywords or []) if k.strip()]
    chapter_errors, chapters = validate_chapters(stripped)

    checks = []

    def add(name, status, detail):
        checks.append({"check": name, "status": status, "detail": detail})

    add(
        "LENGTH",
        "FAIL" if chars > LIMIT else "PASS",
        f"{chars} / {LIMIT} characters"
        + (f", {chars - LIMIT} over YouTube's 5,000-char cap" if chars > LIMIT else ""),
    )

    if not first_line:
        add("ABOVE THE FOLD", "FAIL", "description opens on a blank line")
    elif first_line.startswith("#"):
        add("ABOVE THE FOLD", "FAIL", "opens on a hashtag instead of the video value & link")
    elif len(first_line) > cut:
        add(
            "ABOVE THE FOLD",
            "WARN",
            f"first line is {len(first_line)} chars, truncated at {cut} chars before '...more'",
        )
    else:
        add(
            "ABOVE THE FOLD",
            "PASS",
            f"first line ({len(first_line)} chars) fits cleanly inside the {cut}-char fold",
        )

    # Clickable link check above the fold
    above_fold_links = LINK_RE.findall(window)
    near_top_links = LINK_RE.findall(stripped[:220])
    if LINK_IN_BIO_RE.search(stripped):
        add(
            "CLICKABLE LINK",
            "FAIL",
            "says 'link in bio' - YouTube descriptions support clickable https:// links directly",
        )
    elif bare_domains and not links:
        add(
            "CLICKABLE LINK",
            "WARN",
            f"found bare domain ({bare_domains[0]}) without https:// - add https:// so it auto-links",
        )
    elif above_fold_links:
        add(
            "CLICKABLE LINK",
            "PASS",
            f"{len(above_fold_links)} clickable link(s) inside the {cut}-char above-the-fold preview",
        )
    elif near_top_links:
        add(
            "CLICKABLE LINK",
            "WARN",
            f"clickable link appears by char 220, just past the {cut}-char fold - move higher if clicks are the goal",
        )
    elif links:
        add(
            "CLICKABLE LINK",
            "WARN",
            f"{len(links)} clickable link(s) buried below the {cut}-char fold - viewers rarely tap '...more' just to find a link",
        )
    else:
        add(
            "CLICKABLE LINK",
            "WARN",
            "no clickable https:// link found (fine for pure watch-session videos, missed opportunity if you have a resource/offer)",
        )

    # Chapter timestamps validator
    if chapter_errors is None:
        if is_short:
            add("CHAPTERS", "PASS", "Shorts do not use chapter timestamps")
        else:
            add("CHAPTERS", "WARN", "no chapter timestamps found (add 00:00 + 3+ chapters >=10s apart for Search & Scrub)")
    elif chapter_errors:
        add("CHAPTERS", "FAIL", "; ".join(chapter_errors))
    else:
        add(
            "CHAPTERS",
            "PASS",
            f"{len(chapters)} valid chapters starting at {chapters[0]['ts']} (strictly ascending, all >=10s)",
        )

    # Hashtags <= 3 check
    if len(tags) > 15:
        add("HASHTAGS", "FAIL", f"{len(tags)} hashtags - YouTube ignores ALL hashtags when you exceed 15")
    elif len(tags) > HASHTAG_CAP:
        add(
            "HASHTAGS",
            "FAIL" if len(tags) > 5 else "WARN",
            f"{len(tags)} hashtags - YouTube displays only the first {HASHTAG_CAP} above the title; cut the rest",
        )
    elif filler:
        add(
            "HASHTAGS",
            "WARN",
            f"{len(tags)} tag(s), includes generic filler ({', '.join(filler[:3])}) - use specific topic tags",
        )
    else:
        add("HASHTAGS", "PASS", f"{len(tags)} / {HASHTAG_CAP} max displayed tags" + (f": {' '.join(tags)}" if tags else ""))

    if len(asks) == 1:
        add("PRIMARY CTA", "PASS", f"single clear CTA: {asks[0]}")
    elif not asks:
        add("PRIMARY CTA", "WARN", "no clear CTA (next video, resource link, or question)")
    else:
        add("PRIMARY CTA", "WARN", f"{len(asks)} competing CTAs ({', '.join(asks)}) - pick one primary action")

    if keywords:
        low = stripped.lower()
        found = [k for k in keywords if k.lower() in low]
        missing = [k for k in keywords if k.lower() not in low]
        in_fold = [k for k in found if k.lower() in window.lower()]
        status = "PASS" if not missing else ("WARN" if found else "FAIL")
        add(
            "SEARCH TERMS",
            status,
            f"{len(found)}/{len(keywords)} present"
            + (f", {len(in_fold)} inside first {cut} chars" if found else "")
            + (f". Missing: {', '.join(missing)}" if missing else ""),
        )

    fails = sum(1 for c in checks if c["status"] == "FAIL")
    warns = sum(1 for c in checks if c["status"] == "WARN")
    verdict = "FIX" if fails else ("REVIEW" if warns else "READY")

    return {
        "characters": chars,
        "limit": LIMIT,
        "truncate_at": cut,
        "visible": window,
        "truncated": truncated,
        "first_line_chars": len(first_line),
        "links": links,
        "chapters": chapters,
        "hashtags": tags,
        "asks": asks,
        "checks": checks,
        "verdict": verdict,
    }


def render(a, out=sys.stdout):
    head = (
        f"DESCRIPTION LINT  ·  {a['characters']} / {a['limit']} chars  ·  "
        f"{len(a['chapters'])} chapters  ·  {len(a['hashtags'])} hashtags"
    )
    print("\n" + head, file=out)
    print("=" * max(len(head), 64), file=out)
    render_box(a["visible"], a["truncated"], out=out)
    print("", file=out)
    for c in a["checks"]:
        print(f"  {c['status']:<5} {c['check']:<17} {c['detail']}", file=out)
    print("-" * max(len(head), 64), file=out)
    print(f"  VERDICT  {a['verdict']}\n", file=out)


def main():
    ap = argparse.ArgumentParser(description="Lint a YouTube video or Shorts description.")
    ap.add_argument("input", nargs="?", default="-", help="description file, or - for stdin")
    ap.add_argument("--truncate", type=int, default=TRUNCATE,
                    help=f"above-the-fold characters before '...more' (default {TRUNCATE})")
    ap.add_argument("--keywords", default="", help="comma-separated YouTube search terms")
    ap.add_argument("--short", action="store_true", help="lint as a Shorts description (chapters not expected)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
    a = analyse(raw, cut=args.truncate, keywords=args.keywords.split(","), is_short=args.short)
    if args.json:
        print(json.dumps(a, indent=2, ensure_ascii=False))
    else:
        render(a)
    sys.exit(0 if a["verdict"] == "READY" else 1)


if __name__ == "__main__":
    main()
