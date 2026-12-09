#!/usr/bin/env python3
"""
swipe.py - rank competitor YouTube videos or Shorts by outlier multiple over
each channel's own median (or subscriber count), name the title/hook formula,
and write swipe.md.

Raw YouTube view counts mislead: a 2,000,000-subscriber channel pulling 300,000
views had an average Tuesday; an 8,000-subscriber channel pulling 300,000
views found packaging that broke out of its core audience.

Input is a tab-separated file with header columns:
    channel   subscribers   median   views   title
    (or `hook` instead of `title` when classifying Shorts)

By default classifies titles against ../yt-title/titles.json and scores via
titlescore.py. Pass --hooks ../yt-short/hooks.json to classify and score
YouTube Shorts hooks instead.

Usage
  python3 swipe.py captured.tsv
  python3 swipe.py shorts.tsv --hooks ../yt-short/hooks.json --out ~/.gemini/config/youtube/swipe.md
  python3 swipe.py captured.tsv --json
"""

import argparse
import json
import os
import re
import statistics
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_TITLES = os.path.join(HERE, "..", "yt-title", "titles.json")
WORD_RE = re.compile(r"[A-Za-z0-9$%'’-]+")


def parse_count(val):
    if not val:
        return None
    s = val.strip().lower().replace(" ", "")
    m = re.match(r"^([\d.,]+)\s*(rb|ribu|jt|juta|k|m|b)$", s)
    if m:
        num = float(m.group(1).replace(",", "."))
        mult = {"k": 1_000, "rb": 1_000, "ribu": 1_000, "m": 1_000_000, "jt": 1_000_000, "juta": 1_000_000, "b": 1_000_000_000}[m.group(2)]
        return int(num * mult)
    digits = re.sub(r"[^\d]", "", s)
    return int(digits) if digits else None


def load_scorer(is_shorts):
    try:
        if is_shorts:
            sys.path.insert(0, os.path.join(HERE, "..", "yt-short"))
            from hookscore import run as score_hook
            return lambda text: score_hook(text)[1:3]
        sys.path.insert(0, os.path.join(HERE, "..", "yt-title"))
        from titlescore import run as score_title
        return lambda text: score_title(text)[1:3]
    except Exception:
        return None


def load_formulas(path):
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception:
        return None, False
    items = d.get("titles") or d.get("hooks") or []
    is_shorts = "hooks" in d and "titles" not in d
    by_id = {h["id"]: h for h in items}
    order = d.get("classify_order") or sorted(by_id)
    compiled = [
        (by_id[i]["id"], by_id[i]["name"], re.compile(by_id[i]["match"], re.IGNORECASE))
        for i in order
        if i in by_id and by_id[i].get("match")
    ]
    return compiled, is_shorts


def classify(text, formulas):
    if not formulas:
        return None, "unclassified"
    for fid, name, pattern in formulas:
        if pattern.search(text):
            return fid, name
    return None, "unclassified"


def read_rows(path):
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    lines = [l for l in raw.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    if not lines:
        return []
    head = [c.strip().lower() for c in lines[0].split("\t")]
    has_header = "views" in head and ("title" in head or "hook" in head)
    if has_header:
        cols, body = head, lines[1:]
    else:
        cols, body = ["channel", "subscribers", "median", "views", "title"], lines

    rows = []
    for line in body:
        cells = line.split("\t")
        if len(cells) < len(cols):
            cells += [""] * (len(cols) - len(cells))
        r = dict(zip(cols, [c.strip() for c in cells]))
        views = parse_count(r.get("views", ""))
        subs = parse_count(r.get("subscribers") or r.get("followers") or "")
        median = parse_count(r.get("median", ""))
        text = r.get("title") or r.get("hook") or ""
        chan = r.get("channel") or r.get("account") or ""
        if views and text:
            rows.append({
                "channel": chan,
                "subscribers": subs,
                "median": median,
                "views": views,
                "text": text,
                "field": "hook" if ("hook" in r and not r.get("title")) else "title",
            })
    return rows


def analyse(rows, formulas, scorer=None, is_shorts=False):
    used_median = any(r.get("median") for r in rows)
    for r in rows:
        base = r.get("median") or r.get("subscribers") or 0
        r["baseline"] = base
        r["outlier"] = round(r["views"] / base, 2) if base else None
        r["formula_id"], r["formula"] = classify(r["text"], formulas)
        r["words"] = len(WORD_RE.findall(r["text"]))
        r["chars"] = len(r["text"])
        if scorer:
            overall, verdict = scorer(r["text"])
            r["score"], r["verdict"] = round(overall, 1), verdict
        else:
            r["score"], r["verdict"] = None, None

    ranked = sorted(rows, key=lambda r: -(r["outlier"] or 0))
    third = max(1, len(ranked) // 3)
    top, bottom = ranked[:third], ranked[-third:]

    def med(items, key):
        vals = [i[key] for i in items if i.get(key) is not None]
        return round(statistics.median(vals), 1) if vals else None

    counts = {}
    for r in top:
        counts[r["formula"]] = counts.get(r["formula"], 0) + 1

    return {
        "mode": "shorts" if is_shorts else "long-form",
        "baseline": "channel median" if used_median else "subscriber count",
        "n": len(ranked),
        "channels": len({r["channel"] for r in ranked if r["channel"]}),
        "items": ranked,
        "top_formulas": sorted(counts.items(), key=lambda kv: -kv[1]),
        "top_score": med(top, "score"),
        "bottom_score": med(bottom, "score"),
        "top_words": med(top, "words"),
        "bottom_words": med(bottom, "words"),
        "unclassified": sum(1 for r in ranked if r["formula"] == "unclassified"),
    }


def render(a, out=sys.stdout):
    score_lbl = "hook" if a["mode"] == "shorts" else "title"
    head = (
        f"SWIPE FILE ({a['mode']})  ·  {a['n']} uploads  ·  {a['channels']} channels  ·  "
        f"baseline: {a['baseline']}"
    )
    print("\n" + head, file=out)
    print("=" * max(len(head), 80), file=out)
    for r in a["items"]:
        mult = f"{r['outlier']:.1f}x" if r["outlier"] else "   ?"
        score = f"{r['score']:.0f}" if r["score"] is not None else " -"
        fid = f"#{r['formula_id']:<2}" if r["formula_id"] else "-  "
        print(
            f"  {mult:>7}  {score_lbl} {score:>3}  {fid} {r['formula'][:24]:<24} "
            f"{r['channel'][:16]:<16} {r['views']:>10,}",
            file=out,
        )
        print(f"           \"{r['text'][:96]}\"", file=out)
    print("-" * max(len(head), 80), file=out)
    print("WHAT IS OUTPERFORMING IN THIS BATCH", file=out)
    if a["top_formulas"]:
        print("  top third by outlier:  " + ", ".join(f"{n} x{c}" for n, c in a["top_formulas"][:4]), file=out)
    if a["top_score"] is not None:
        print(f"  median {score_lbl} score:   top {a['top_score']:.0f}  vs bottom {a['bottom_score']:.0f}", file=out)
    print(f"  median word length:    top {a['top_words']} words  vs bottom {a['bottom_words']} words", file=out)
    print(
        f"  unclassified:          {a['unclassified']} of {a['n']}. Review those manually for new patterns.",
        file=out,
    )
    print(
        "\n  Twelve uploads give hints; forty across six channels show a pattern.\n",
        file=out,
    )


def to_markdown(a):
    score_lbl = "hook" if a["mode"] == "shorts" else "title"
    lines = [
        "# YouTube Swipe File",
        "",
        f"{a['n']} {a['mode']} uploads across {a['channels']} channels. Ranked by outlier multiple over {a['baseline']}.",
        "",
    ]
    for r in a["items"]:
        mult = f"{r['outlier']:.1f}x" if r["outlier"] else "?"
        lines += [
            f"## {mult}  {r['formula']}  ({r['channel']})",
            f"- views: {r['views']:,}  baseline: {r['baseline']:,}",
            f"- {score_lbl} score: {r['score']}  words: {r['words']}  chars: {r['chars']}",
            f"- {r['field']}: \"{r['text']}\"",
            "",
        ]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Rank collected YouTube videos or Shorts by outlier multiple.")
    ap.add_argument("input", nargs="?", default="-", help="TSV file, or - for stdin")
    ap.add_argument("--hooks", default=DEFAULT_TITLES,
                    help="path to titles.json (default) or ../yt-short/hooks.json for Shorts")
    ap.add_argument("--out", help="write swipe file markdown to this path")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    rows = read_rows(args.input)
    if not rows:
        print("no usable rows. Need a TSV with channel, subscribers/median, views, and title or hook.", file=sys.stderr)
        sys.exit(2)

    formulas, is_shorts = load_formulas(args.hooks)
    if not is_shorts and all(r["field"] == "hook" for r in rows) and "hooks.json" in args.hooks:
        is_shorts = True
    scorer = load_scorer(is_shorts)
    a = analyse(rows, formulas, scorer=scorer, is_shorts=is_shorts)

    if not formulas:
        print("note: formula file not found, formulas not named. Pass --hooks.", file=sys.stderr)
    if scorer is None:
        print("note: scorer module not importable, scores skipped.", file=sys.stderr)

    if args.json:
        print(json.dumps(a, indent=2, ensure_ascii=False))
    else:
        render(a)

    if args.out:
        path = os.path.expanduser(args.out)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8").write(to_markdown(a))
        print(f"wrote {path}", file=sys.stderr)


if __name__ == "__main__":
    main()
