#!/usr/bin/env python3
"""
beats.py - turn a YouTube long-form or Shorts script into a timed beat sheet
before you hit record.

Supports two platform modes:
  --mode long   (default 150 wpm)
                Checks the 30-second intro hook & payoff promise, concrete
                markers inside the first 30s, re-hook / pattern-interrupt
                density roughly every 60-90s, long static stretches, and
                end-screen wrap-up traps.
  --mode short  (default 165 wpm)
                Checks the 3-second swipe-stop hook, 4-second max beat pacing,
                runs of abstract beats, and replay loop back to beat 1.

Timings estimate spoken delivery at --wpm; measure yourself reading two
minutes out loud and pass your real rate.

Usage
  python3 beats.py script.txt --mode long --target 480
  python3 beats.py short.txt --mode short --target 35
  python3 beats.py script.txt --wpm 145 --json
"""

import argparse
import json
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

WORD_RE = re.compile(r"[A-Za-z0-9$%'’-]+")
SENT_RE = re.compile(r"[^.!?\n]+[.!?\n]*")
CONCRETE_RE = re.compile(
    r"(?:\$\s?\d|(?i:\brp\.?\s?\d)|\b\d[\d.,]*(?i:\s?(?:%|k\b|m\b|rb\b|jt\b|ribu\b|juta\b))?|(?<!^)\b[A-Z][a-z]{2,}\b)",
    re.MULTILINE,
)

GREETING_RE = re.compile(
    r"(?i)^\s*(?:hey guys|hi guys|hello everyone|what'?s up|welcome back|in today'?s video|"
    r"halo guys|hai guys|halo semuanya|selamat datang|di video kali ini|pada video kali ini)"
)

PAYOFF_RE = re.compile(
    r"(?i)\b(?:how|why|show|prove|result|without|instead|mistake|cost|secret|reason|fix|"
    r"exact|step|test|tested|versus|vs|truth|by the end|cara|kenapa|bukti|hasil|tanpa|"
    r"kesalahan|rahasia|ternyata|rugi|hemat|gagal|bongkar|bedah)\b|\?"
)

REHOOK_CUE_RE = re.compile(
    r"(?i)(?:\[(?:re-?hook|chapter|pattern|cut|proof|demo|b-?roll|graphic|step[^\]]*)\]"
    r"|^##\s+"
    r"|\b(?:now here'?s|but here'?s|here'?s the catch|here'?s the problem|wait until|"
    r"that'?s when|plot twist|on the other hand|the second|the third|mistake #?\d|"
    r"step \d|part \d|reason #?\d|number \d|"
    r"tapi tunggu|nah masalahnya|ternyata|yang bikin kaget|langkah ke-?\d|kesalahan ke-?\d|bagian ke-?\d)\b"
    r"|\?)"
)

WRAPUP_TRAP_RE = re.compile(
    r"(?i)\b(?:thanks (?:so much )?for watching|thank you (?:guys )?for watching|"
    r"in conclusion|to wrap up|that'?s all for today|see you in the next|"
    r"terima kasih sudah menonton|sekian video kali ini|sampai jumpa di video)\b"
)

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "if", "of", "to", "in", "on", "for",
    "with", "that", "this", "it", "is", "are", "was", "were", "be", "been",
    "you", "your", "i", "my", "me", "we", "our", "they", "them", "he", "she",
    "so", "just", "not", "no", "do", "did", "does", "have", "has", "had",
    "will", "can", "at", "as", "by", "from", "out", "up", "off", "one", "all",
    "yang", "dan", "atau", "tapi", "jika", "kalau", "untuk", "di", "ke", "dari",
    "ini", "itu", "adalah", "aku", "saya", "kamu", "kita", "mereka", "nya",
    "aja", "saja", "juga", "sudah", "udah", "belum", "tidak", "gak", "nggak",
}


def words(text):
    cleaned = re.sub(r"(?<=\d)[,.](?=\d)", "", text)
    return WORD_RE.findall(cleaned)


def pretty(token):
    return re.sub(r"(\d)(?=(\d{3})+$)", r"\1,", token)


def tc(seconds):
    m, s = divmod(seconds, 60)
    return f"{int(m)}:{s:04.1f}"


def split_beats(raw, wps, max_beat):
    beats = []
    for line in [l.strip() for l in raw.splitlines()]:
        if not line:
            continue
        if len(words(line)) / wps <= max_beat * 1.35:
            beats.append(line)
            continue
        parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", line) if p.strip()]
        buf = ""
        for part in parts:
            candidate = (buf + " " + part).strip()
            if buf and len(words(candidate)) / wps > max_beat:
                beats.append(buf)
                buf = part
            else:
                buf = candidate
        if buf:
            beats.append(buf)
    return beats


def analyse_short(rows, total, wpm, wps, target):
    hook_window = 3.0
    max_beat = 4.0
    abstract_run = 3

    for r in rows:
        if r["n"] == 1 or r["start"] + r["dur"] <= hook_window:
            r["label"] = "HOOK"
    rows[-1]["label"] = "CTA" if rows[-1]["label"] != "HOOK" else "HOOK/CTA"
    half = total / 2
    for r in rows:
        if not r["label"] and r["start"] <= half < r["start"] + r["dur"]:
            r["label"] = "MID"

    notes = []
    if rows[0]["dur"] > hook_window:
        rows[0]["flags"].append(f"hook runs {rows[0]['dur']:.1f}s, past {hook_window:.0f}s")
        notes.append(
            f"Beat 1 takes {rows[0]['dur']:.1f}s. Cut it to {int(hook_window * wps)} words or fewer "
            "or viewers swipe away before the hook lands."
        )
    if GREETING_RE.search(rows[0]["text"]):
        rows[0]["flags"].append("opens with a greeting/preamble")
        notes.append("Beat 1 opens on a greeting/preamble. Start at the payoff sentence.")
    if rows[0]["concrete"] == 0:
        notes.append("Beat 1 has no number, currency, or specific name.")

    long_beats = []
    for r in rows:
        if r["dur"] > max_beat:
            r["flags"].append(f"{r['dur']:.1f}s on one beat")
            long_beats.append(r["n"])
    if long_beats:
        notes.append(
            f"Beat(s) {', '.join(map(str, long_beats))} exceed {max_beat:.0f}s. "
            "Split the line or cut to a new visual frame inside it."
        )

    run, start = 0, None
    for r in rows:
        if r["concrete"] == 0:
            run += 1
            start = start if start is not None else r["n"]
            if run == abstract_run:
                notes.append(
                    f"Beats {start}-{r['n']} have nothing concrete. Put a number, currency, or name in one."
                )
        else:
            run, start = 0, None

    first = {w.lower() for w in words(rows[0]["text"]) if w.lower() not in STOPWORDS}
    last = {w.lower() for w in words(rows[-1]["text"]) if w.lower() not in STOPWORDS}
    loop = sorted(pretty(w) for w in (first & last) if len(w) > 2)
    if loop:
        notes.append(
            f"Loops: final beat echoes \"{', '.join(loop[:3])}\" from beat 1 for higher replay rate."
        )
    else:
        notes.append(
            "No loop: final beat shares no keyword with beat 1. Echoing one word from the hook earns free replays."
        )

    if total > 60:
        notes.append(
            f"Runs ~{total:.1f}s. Shorts support up to 3 minutes, but past 60s every beat needs tighter visual stakes to hold completion."
        )

    if target:
        delta = total - target
        if abs(delta) <= target * 0.1:
            notes.append(f"Length is on target ({total:.1f}s vs {target}s).")
        elif delta > 0:
            notes.append(f"{delta:.1f}s over target. Cut ~{int(delta * wps)} words.")
        else:
            notes.append(f"{-delta:.1f}s under target. Add ~{int(-delta * wps)} words or shoot tight.")

    return {
        "mode": "short",
        "wpm": wpm,
        "target": target,
        "total_seconds": round(total, 2),
        "total_words": sum(r["words"] for r in rows),
        "rehook_count": 0,
        "avg_rehook_interval_s": None,
        "beats": rows,
        "notes": notes,
    }


def analyse_long(rows, total, wpm, wps, target):
    intro_window = 30.0
    max_beat = 12.0
    rehook_max_gap = 90.0
    abstract_run = 4

    rehook_times = []
    for r in rows:
        end_t = r["start"] + r["dur"]
        if r["start"] < intro_window:
            r["label"] = "INTRO"
        elif REHOOK_CUE_RE.search(r["text"]):
            r["label"] = "REHOOK"
            rehook_times.append(r["start"])
    if rows[-1]["label"] not in ("INTRO",):
        rows[-1]["label"] = "END/CTA"

    notes = []

    # 1. 30-second intro hook & payoff promise
    intro_beats = [r for r in rows if r["start"] < intro_window]
    intro_text = " ".join(r["text"] for r in intro_beats)
    intro_concrete = sum(r["concrete"] for r in intro_beats)
    has_payoff = bool(PAYOFF_RE.search(intro_text))
    if GREETING_RE.search(rows[0]["text"]):
        rows[0]["flags"].append("greeting/channel intro wastes 0:00")
        notes.append(
            "0:00 opens with a greeting or 'in today's video'. YouTube's 30-second retention cliff happens here; open on the tension or result instead."
        )
    if intro_concrete == 0:
        notes.append(
            "First 30 seconds have zero concrete numbers, names, or currency markers. Anchor the intro with something verifiable."
        )
    if not has_payoff:
        notes.append(
            "First 30 seconds lack an explicit payoff promise (why keep watching past 0:30). State the stake or exact question you are answering."
        )
    if intro_concrete > 0 and has_payoff and not GREETING_RE.search(rows[0]["text"]):
        notes.append(
            f"30s intro check PASS: {intro_concrete} concrete marker(s) and a clear payoff promise inside 0:00-0:30."
        )

    # 2. Single long uninterrupted beats (>12s)
    long_beats = []
    for r in rows:
        if r["dur"] > max_beat:
            r["flags"].append(f"{r['dur']:.1f}s block — add visual/B-roll shift")
            long_beats.append(r["n"])
    if long_beats:
        notes.append(
            f"Beat(s) {', '.join(map(str, long_beats))} run over {max_beat:.0f}s. Mark B-roll, screen zooms, or split the thought."
        )

    # 3. Re-hook / pattern-interrupt density every 60-90s
    body_start = min(intro_window, total)
    if total > 90.0:
        anchors = [body_start] + [t for t in rehook_times if t > body_start] + [total]
        long_gaps = []
        for a, b in zip(anchors, anchors[1:]):
            gap = b - a
            if gap > rehook_max_gap:
                long_gaps.append((a, b, gap))
        if not rehook_times:
            notes.append(
                f"0 re-hooks / pattern interrupts detected across {tc(total)}. Add explicit resets, chapter turns, or visual proof shifts every 60-90s."
            )
        elif long_gaps:
            span_txt = ", ".join(f"{tc(a)}-{tc(b)} ({g:.0f}s)" for a, b, g in long_gaps[:3])
            notes.append(
                f"Pattern-interrupt gap >90s at: {span_txt}. Insert a re-hook, contrast turn, or [VISUAL] reset."
            )
        else:
            intervals = [b - a for a, b in zip(anchors, anchors[1:])]
            avg_gap = sum(intervals) / len(intervals)
            notes.append(
                f"Re-hook cadence PASS: {len(rehook_times)} pattern interrupt(s), averaging every {avg_gap:.0f}s (target 60-90s)."
            )
    else:
        notes.append(
            f"Script is ~{total:.0f}s total; re-hook cadence check applies mainly to videos over 90s."
        )

    # 4. Concrete density run check
    run, start = 0, None
    for r in rows:
        if r["concrete"] == 0:
            run += 1
            start = start if start is not None else r["n"]
            if run == abstract_run:
                notes.append(
                    f"Beats {start}-{r['n']} have nothing concrete. Ground the explanation with an example, metric, or tool name."
                )
        else:
            run, start = 0, None

    # 5. End-screen wrap-up trap
    tail_text = " ".join(r["text"] for r in rows[-2:])
    if WRAPUP_TRAP_RE.search(tail_text):
        rows[-1]["flags"].append("wrap-up phrase triggers click-off before End Screen")
        notes.append(
            "Closing contains a wrap-up cue ('thanks for watching' / 'in conclusion'). Viewers leave the second they hear a goodbye; bridge straight into the next video instead."
        )

    if target:
        delta = total - target
        if abs(delta) <= target * 0.1:
            notes.append(f"Length is on target ({total:.1f}s vs {target}s).")
        elif delta > 0:
            notes.append(f"{delta:.1f}s over target. Cut ~{int(delta * wps)} words.")
        else:
            notes.append(f"{-delta:.1f}s under target. Add ~{int(-delta * wps)} words or keep it tight.")

    avg_interval = None
    if total > 90.0 and rehook_times:
        anchors = [body_start] + [t for t in rehook_times if t > body_start] + [total]
        intervals = [b - a for a, b in zip(anchors, anchors[1:])]
        avg_interval = round(sum(intervals) / len(intervals), 1)

    return {
        "mode": "long",
        "wpm": wpm,
        "target": target,
        "total_seconds": round(total, 2),
        "total_words": sum(r["words"] for r in rows),
        "rehook_count": len(rehook_times),
        "avg_rehook_interval_s": avg_interval,
        "beats": rows,
        "notes": notes,
    }


def analyse(raw, mode="long", wpm=None, target=None):
    if wpm is None:
        wpm = 150.0 if mode == "long" else 165.0
    wps = wpm / 60.0
    max_beat = 12.0 if mode == "long" else 4.0
    beats = split_beats(raw, wps, max_beat)
    if not beats:
        return None

    rows, clock = [], 0.0
    for i, text in enumerate(beats):
        n = len(words(text))
        dur = n / wps
        rows.append({
            "n": i + 1,
            "start": round(clock, 2),
            "dur": round(dur, 2),
            "words": n,
            "text": text,
            "concrete": len(CONCRETE_RE.findall(text)),
            "label": "",
            "flags": [],
        })
        clock += dur
    total = clock

    if mode == "short":
        return analyse_short(rows, total, wpm, wps, target)
    return analyse_long(rows, total, wpm, wps, target)


def render(a, out=sys.stdout):
    head = (
        f"BEAT SHEET ({a['mode'].upper()})  ·  {a['total_words']} words  ·  "
        f"~{tc(a['total_seconds'])} ({a['total_seconds']:.1f}s) at {a['wpm']:.0f} wpm"
        + (f"  ·  target {a['target']:.0f}s" if a["target"] else "")
    )
    print("\n" + head, file=out)
    print("=" * max(len(head), 74), file=out)
    for r in a["beats"]:
        label = f"{r['label']:<8}" if r["label"] else " " * 8
        snippet = r["text"] if len(r["text"]) <= 74 else r["text"][:71] + "..."
        print(f"  {tc(r['start']):>6}  {r['dur']:4.1f}s  {label}{snippet}", file=out)
        for f in r["flags"]:
            print(f"  {'':>6}  {'':>5}  {'':<8}^ {f}", file=out)
    print("-" * max(len(head), 74), file=out)
    for n in a["notes"]:
        print(f"  - {n}", file=out)
    print("", file=out)


def main():
    ap = argparse.ArgumentParser(description="Time a YouTube long-form or Shorts script into a beat sheet.")
    ap.add_argument("input", nargs="?", default="-", help="script file, or - for stdin")
    ap.add_argument("--mode", choices=["long", "short"], default="long",
                    help="long (default 150 wpm, 30s intro + 60-90s re-hooks) or short (165 wpm, 3s hook + 4s beats)")
    ap.add_argument("--wpm", type=float, help="speaking rate (defaults: 150 long, 165 short)")
    ap.add_argument("--target", type=float, help="target length in seconds")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
    a = analyse(raw, mode=args.mode, wpm=args.wpm, target=args.target)
    if not a:
        print("empty script", file=sys.stderr)
        sys.exit(2)
    if args.json:
        print(json.dumps(a, indent=2, ensure_ascii=False))
    else:
        render(a)
    sys.exit(0)


if __name__ == "__main__":
    main()
