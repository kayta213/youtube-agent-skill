#!/usr/bin/env python3
"""
hookscore.py - score the first line of a YouTube Short on five properties
that correlate with stopping the swipe in the Shorts Feed ("Viewed vs Swiped
Away"), and rank candidate hooks against each other.

What this is: five local heuristics computed from text alone across English
and Indonesian markers:
  - LENGTH      lands in <= 3 seconds spoken (~5-12 words) and <= 60 chars
  - SPECIFICITY concrete numbers, currency ($, Rp, rb, jt), years, proper nouns
  - STAKES      tension, loss, contrast, or negation words (EN + ID)
  - FRONTLOAD   payload arrives in the first 4 words without weak greetings
  - ADDRESS     aimed directly at the viewer ("you", "kamu") or imperative

What this is NOT: a view or Viewed% predictor. Text heuristics catch weak
openers ("Hey guys", "Subscribe for Part 2", preambles, zero specifics);
actual Shorts retention depends on frame-1 visuals, audio, pacing, and the
Shorts Feed audience. Trust YouTube Studio retention over this script.

Usage
  python3 hookscore.py hooks.txt
  python3 hookscore.py --hook "Nobody tells you 65% Viewed on Shorts still dies."
  python3 hookscore.py hooks.txt --json
"""

import argparse
import json
import re
import statistics
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

WORD_RE = re.compile(r"[A-Za-z0-9$%'’-]+")
NUMBER_RE = re.compile(
    r"(?:\$\s?\d[\d,.]*(?:\s?[kmb])?)"
    r"|(?:rp\.?\s?\d[\d.,]*(?:\s?(?:rb|ribu|jt|juta|miliar|milyar|k|m))?)"
    r"|(?:\b\d[\d.,]*\s?(?:%|x\b|k\b|m\b|rb\b|jt\b|ribu\b|juta\b|hrs?\b|hours?\b|mins?\b|minutes?\b|days?\b|weeks?\b|months?\b|years?\b|hari\b|minggu\b|bulan\b|tahun\b|jam\b)?)",
    re.IGNORECASE,
)
PROPER_RE = re.compile(r"(?<!^)\b[A-Z][a-z]{2,}\b")
HASHTAG_RE = re.compile(r"(?:^|\s)#\w+")
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF☀-➿]")

SPOKEN_NUMBERS = {
    "zero", "two", "three", "four", "five", "six", "seven", "eight", "nine",
    "ten", "eleven", "twelve", "fifteen", "twenty", "thirty", "forty", "fifty",
    "sixty", "seventy", "eighty", "ninety", "hundred", "thousand", "million",
    "billion", "dozen", "half", "twice", "triple",
    "nol", "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan",
    "sembilan", "sepuluh", "sebelas", "seratus", "seribu", "ribu", "rb",
    "juta", "sejuta", "jt", "miliar", "milyar", "setengah",
}

MONEY_WORDS = {
    "dollars", "dollar", "bucks", "grand", "percent", "cents", "millionaire",
    "billionaire", "revenue", "profit", "salary", "rent",
    "rupiah", "rp", "persen", "omzet", "gaji", "modal", "biaya", "untung", "rugi",
}

STAKES = {
    # English
    "stop", "never", "wrong", "mistake", "mistakes", "lost", "lose", "losing",
    "cost", "costs", "broke", "broken", "failed", "failure", "fail", "nobody",
    "no", "not", "don't", "dont", "doesn't", "didn't", "can't", "won't",
    "quit", "quitting", "fired", "deleted", "delete", "killed", "kills", "kill",
    "replaced", "replaces", "cut", "beat", "free", "paid", "charged", "hired",
    "saved", "first", "banned", "illegal", "worst", "hate", "hated", "wasted",
    "waste", "scam", "lie", "lied", "lying", "truth", "secret", "hidden",
    "stole", "stolen", "before", "until", "instead", "but", "except", "unless",
    "problem", "risk", "danger", "warning", "regret", "wish", "should",
    "shouldn't", "still", "already", "only", "without", "versus", "vs",
    "actually", "died", "dies", "dead",
    # Indonesian
    "jangan", "berhenti", "rugi", "gratis", "hemat", "salah", "gagal",
    "rahasia", "bocor", "kena", "hilang", "habis", "boncos", "bangkrut",
    "ditipu", "bohong", "palsu", "bahaya", "peringatan", "nyesel", "menyesal",
    "terlarang", "dihapus", "diblokir", "dipecat", "ganti", "diganti",
    "bukan", "tanpa", "kecuali", "masalah", "risiko", "jebakan", "parah",
    "fatal", "hancur", "anjlok", "sepi", "kalah", "ternyata", "awas",
}

WEAK_OPENERS = [
    "so", "ok", "okay", "hey", "hi", "hello", "guys", "yo", "alright",
    "welcome", "today", "basically", "honestly", "look", "listen", "um",
    "just", "let", "lets", "let's", "i wanted", "i want", "one of",
    "have you", "did you", "do you", "are you", "in this", "in today",
    "the thing", "a lot", "there is", "there are", "this is", "it is",
    "as a", "when it", "if you've", "you know",
    # Indonesian
    "halo", "hai", "oke", "jadi", "nah", "selamat datang", "di video",
    "pada video", "kali ini", "sebelum kita", "teman-teman", "temen-temen",
]

IMPERATIVES = {
    "stop", "steal", "copy", "delete", "try", "watch", "read", "save",
    "use", "build", "make", "write", "send", "take", "start", "quit",
    "never", "always", "don't", "dont", "do", "put", "run", "check",
    "jangan", "berhenti", "coba", "lihat", "tonton", "simak", "cek", "ganti",
    "hapus", "pakai", "gunakan", "mulai", "buat", "bikin", "simpan", "hindari",
    "awas", "catat", "tiru", "ambil",
}

DEALBREAKERS = [
    (re.compile(r"(?i)^\s*(?:stop scrolling|don'?t scroll|don'?t swipe|jangan di-?skip|jangan scroll)"),
     "Attention-begging opener ('stop scrolling' / 'jangan di-skip'). Swipes happen faster when you ask."),
    (re.compile(r"(?i)\b(?:subscribe for part\s*\d|follow for part\s*\d|like (?:and|&) subscribe|jangan lupa subscribe)\b"),
     "Shorts dealbreaker ('subscribe for part 2' / 'like and subscribe') inside the hook destroys Viewed%."),
    (re.compile(r"(?i)\b(?:in (?:this|today'?s) (?:video|short)|i'?m going to show you|i'?ll show you how|di video kali ini|kali ini (?:aku|saya|gue) mau)\b"),
     "Video preamble. Cut the setup and start on the payoff."),
    (re.compile(r"(?i)^\s*(?:hey |hi |what'?s up |welcome (?:back|to)|halo guys|hai guys|selamat datang)"),
     "Greeting opener. Shorts viewers swipe away during greetings."),
    (HASHTAG_RE,
     "Hashtag in the spoken hook. Hashtags belong in the Shorts description (3 max)."),
    (EMOJI_RE,
     "Emoji in the hook line. Keep spoken hooks clean; put visual cues in the on-screen card."),
]


def clamp(n):
    return max(0.0, min(100.0, n))


def words(text):
    cleaned = re.sub(r"(?<=\d)[,.](?=\d)", "", text)
    return WORD_RE.findall(cleaned)


def check_length(text):
    w = words(text)
    n = len(w)
    secs = n / 2.75  # ~165 wpm spoken pace for Shorts
    chars = len(text.strip())
    if 5 <= n <= 12:
        score = 100.0
    elif n < 5:
        score = clamp(100 - (5 - n) * 20)
    else:
        score = clamp(100 - (n - 12) * 11)
    if chars > 60:
        score -= 12
    return clamp(score), f"{n} words, {chars} chars, ~{secs:.1f}s spoken (want 5-12 words)"


def check_specificity(text):
    nums = [n.strip() for n in NUMBER_RE.findall(text) if n.strip()]
    propers = set(PROPER_RE.findall(text))
    low = [w.lower().strip("'’") for w in words(text)]
    spoken = [w for w in low if w in SPOKEN_NUMBERS or w in MONEY_WORDS]
    hits = len(nums) + len(propers) + len(spoken)
    score = 15.0 if hits == 0 else clamp(45 + hits * 30)
    found = ", ".join(nums[:2] + sorted(propers)[:2] + spoken[:2])
    return score, (
        f"{hits} concrete marker(s)"
        + (f": {found}" if found else " - no number, currency, or specific name")
    )


def check_stakes(text):
    w = [x.lower().strip("'’") for x in words(text)]
    markers = sorted({x for x in w if x in STAKES})
    if re.search(r"(?:\$|rp\.?)\s?\d", text, re.IGNORECASE):
        markers.append("a price")
    n = len(markers)
    score = {0: 20.0, 1: 70.0}.get(n, 100.0)
    detail = f"{n} tension marker(s)" + (
        f": {', '.join(markers[:4])}" if markers else " - nothing is at stake in this line"
    )
    return clamp(score), detail


def check_frontload(text):
    w = words(text)
    if not w:
        return 0.0, "empty"
    low = [x.lower().strip("'’") for x in w]
    opener = " ".join(low[:2])
    penalty = 0
    hit_opener = None
    for weak in WEAK_OPENERS:
        if opener.startswith(weak) or low[0] == weak:
            penalty, hit_opener = 30, weak
            break
    payload = None
    for i, token in enumerate(low):
        if (
            token in STAKES
            or token in SPOKEN_NUMBERS
            or token in MONEY_WORDS
            or NUMBER_RE.match(w[i])
            or (i and PROPER_RE.match(w[i]))
        ):
            payload = i
            break
    if payload is None:
        base = 30.0
        where = "no payload word anywhere in the line"
    elif payload <= 3:
        base = 100.0
        where = f"payload at word {payload + 1}"
    elif payload <= 6:
        base = 70.0
        where = f"payload at word {payload + 1}, could move forward"
    else:
        base = 40.0
        where = f"payload at word {payload + 1}, too late"
    detail = where + (f"; weak opener \"{hit_opener}\"" if hit_opener else "")
    return clamp(base - penalty), detail


def check_address(text):
    low = text.lower()
    w = [x.lower().strip("'’") for x in words(text)]
    if re.search(r"\b(?:you|your|you're|youre|yourself|kamu|kalian|lu|lo|elo|anda)\b|\w+mu\b", low):
        return 100.0, "speaks directly to the viewer"
    if w and w[0] in IMPERATIVES:
        return 90.0, f"imperative opener (\"{w[0]}\")"
    if re.search(r"\b(?:i|my|me|we|our|aku|gue|gw|gua|saya|kita|kami)\b", low):
        return 70.0, "first person, no viewer named"
    return 35.0, "third person, nobody in the frame"


CHECKS = ["LENGTH", "SPECIFICITY", "STAKES", "FRONTLOAD", "ADDRESS"]


def run(text):
    results = {
        "LENGTH": check_length(text),
        "SPECIFICITY": check_specificity(text),
        "STAKES": check_stakes(text),
        "FRONTLOAD": check_frontload(text),
        "ADDRESS": check_address(text),
    }
    flags = [msg for pattern, msg in DEALBREAKERS if pattern.search(text)]
    scores = [results[c][0] for c in CHECKS]
    overall = clamp(statistics.mean(scores) * 0.6 + min(scores) * 0.4 - len(flags) * 15)
    verdict = (
        "STRONG"
        if overall >= 70 and min(scores) >= 55 and not flags
        else ("OK" if overall >= 50 else "WEAK")
    )
    return results, overall, verdict, flags


def bar(score, width=24):
    filled = round(score / 100 * width)
    return "#" * filled + "." * (width - filled)


def render_one(text, results, overall, verdict, flags, out=sys.stdout):
    print("\nSHORTS HOOK SCORE", file=out)
    print("=" * 62, file=out)
    print(f"  \"{text.strip()}\"\n", file=out)
    for name in CHECKS:
        score, detail = results[name]
        print(f"  {name:<13} {bar(score)} {score:5.1f}", file=out)
        print(f"  {'':<13} {detail}", file=out)
    print("-" * 62, file=out)
    print(f"  {'HOOK SCORE':<13} {bar(overall)} {overall:5.1f}   {verdict}", file=out)
    for f in flags:
        print(f"\n  DEALBREAKER  {f}", file=out)
    if verdict != "STRONG":
        weakest = min(CHECKS, key=lambda c: results[c][0])
        print(f"\n  Weakest property: {weakest}. Fix that one and re-run.", file=out)
    print("", file=out)


def render_table(rows, out=sys.stdout):
    print("\nSHORTS HOOK RANKING\n" + "=" * 78, file=out)
    for i, r in enumerate(rows, 1):
        mark = "->" if i == 1 else "  "
        hook = r["hook"] if len(r["hook"]) <= 62 else r["hook"][:59] + "..."
        print(f"{mark} {r['score']:5.1f} {r['verdict']:<7} {hook}", file=out)
        print(f"        weakest: {r['weakest']} ({r['checks'][r['weakest']]['score']:.0f})", file=out)
        for f in r["flags"]:
            print(f"        dealbreaker: {f}", file=out)
    print("\nShoot the top one. If the top one is under 50, rewrite the hook before filming.\n",
          file=out)


def main():
    ap = argparse.ArgumentParser(description="Score a YouTube Short hook on five properties.")
    ap.add_argument("input", nargs="?", default="-", help="file with one hook per line, or -")
    ap.add_argument("--hook", help="score a single hook given on the command line")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.hook:
        lines = [args.hook]
    else:
        raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
        lines = [l.strip() for l in raw.splitlines() if l.strip()]
    if not lines:
        print("nothing to score", file=sys.stderr)
        sys.exit(2)

    payload = []
    for line in lines:
        results, overall, verdict, flags = run(line)
        payload.append({
            "hook": line,
            "checks": {k: {"score": round(v[0], 1), "detail": v[1]} for k, v in results.items()},
            "weakest": min(CHECKS, key=lambda c: results[c][0]),
            "flags": flags,
            "score": round(overall, 1),
            "verdict": verdict,
        })

    if args.json:
        print(json.dumps(payload if len(payload) > 1 else payload[0], indent=2, ensure_ascii=False))
        return

    if len(payload) == 1:
        results, overall, verdict, flags = run(lines[0])
        render_one(lines[0], results, overall, verdict, flags)
    else:
        render_table(sorted(payload, key=lambda r: -r["score"]))

    sys.exit(0 if max(p["score"] for p in payload) >= 70 else 1)


if __name__ == "__main__":
    main()
