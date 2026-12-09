#!/usr/bin/env python3
"""
titlescore.py - score a YouTube video title on five packaging properties and
rank candidate titles against each other before you design the thumbnail.

What this is: five local heuristics computed on your machine from text alone.
They evaluate properties strong YouTube titles share across Browse, Suggested,
and Search:
  - LENGTH      fits cleanly before ~65-char truncation (ideal 40-60, max 100)
  - SPECIFICITY concrete numbers, currency ($, Rp, rb, jt), years, proper nouns
  - STAKES      curiosity, cost, contrast, or loss markers (EN + ID)
  - FRONTLOAD   payload arrives inside the first 40 characters
  - CLARITY     readable without episode prefixes, hype spam, or caps shouting

What this is NOT: a CTR predictor. Click-through rate on YouTube depends just
as heavily on the thumbnail pairing, topic demand, and viewer history. Use this
to kill weak, truncated, or cluttered titles before testing thumbnails.

Usage
  python3 titlescore.py titles.txt
  python3 titlescore.py --title "I Replaced Photoshop With Photopea for 30 Days"
  python3 titlescore.py titles.txt --json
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
TITLES_JSON = os.path.join(HERE, "titles.json")

WORD_RE = re.compile(r"[A-Za-z0-9$%'’-]+")
NUMBER_RE = re.compile(
    r"(?:\$\s?\d[\d,.]*(?:\s?[kmb])?)"
    r"|(?:rp\.?\s?\d[\d.,]*(?:\s?(?:rb|ribu|jt|juta|miliar|milyar|k|m))?)"
    r"|(?:\b\d[\d.,]*\s?(?:%|x\b|k\b|m\b|rb\b|jt\b|ribu\b|juta\b|hrs?\b|hours?\b|mins?\b|minutes?\b|days?\b|weeks?\b|months?\b|years?\b|hari\b|minggu\b|bulan\b|tahun\b|jam\b)?)",
    re.IGNORECASE,
)
YEAR_RE = re.compile(r"\b20[2-3]\d\b")
PROPER_RE = re.compile(r"(?<!^)\b[A-Z][A-Za-z0-9]{2,}\b")
ACRONYM_BRAND_RE = re.compile(
    r"\b(?:[A-Z]{2,6}\d*|[a-z]+[A-Z][A-Za-z0-9]*|iPhone|iPad|iOS|macOS|YouTube|"
    r"Photoshop|Photopea|Premiere|Resolve|Figma|Blender|Notion|ChatGPT|Claude|"
    r"Gemini|Python|React|Next\.js|Supabase|Shopify|Stripe|Excel|Obsidian)\b"
)
HASHTAG_RE = re.compile(r"(?:^|\s)#\w+")
CAPS_SHOUT_RE = re.compile(r"\b[A-Z]{2,}\b(?:\s+\b[A-Z]{2,}\b){2,}")
CAPS_PAIR_RE = re.compile(r"\b[A-Z]{2,}\b\s+\b[A-Z]{2,}\b")
EPISODE_PREFIX_RE = re.compile(
    r"(?i)^\s*(?:ep(?:isode)?\.?\s*#?\d+|part\s*\d+|bagian\s*\d+|vlog\s*#?\d+|#\d+)\s*[:|\-–—]"
)
WEAK_PREFIX_RE = re.compile(
    r"(?i)^\s*(?:in this video|today i(?:'m| am) going to|welcome back|hey guys|"
    r"tutorial:|update:|di video kali ini|kali ini (?:aku|saya|gue)|halo guys)"
)
EMPTY_HYPE_RE = re.compile(
    r"(?i)\b(?:must watch|shocking|gone wrong|not clickbait|mind blown|"
    r"insane results?|you won'?t believe|wajib nonton|bikin kaget|viral banget|bukan clickbait)\b"
)

SPOKEN_NUMBERS = {
    # English
    "zero", "two", "three", "four", "five", "six", "seven", "eight", "nine",
    "ten", "eleven", "twelve", "fifteen", "twenty", "thirty", "forty", "fifty",
    "sixty", "seventy", "eighty", "ninety", "hundred", "thousand", "million",
    "billion", "dozen", "half", "twice", "triple",
    # Indonesian
    "nol", "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan",
    "sembilan", "sepuluh", "sebelas", "seratus", "seribu", "ribu", "rb",
    "juta", "sejuta", "jt", "miliar", "milyar", "setengah",
}

MONEY_WORDS = {
    "dollars", "dollar", "bucks", "grand", "percent", "cents", "revenue",
    "profit", "salary", "budget", "cost",
    "rupiah", "rp", "persen", "omzet", "gaji", "modal", "biaya", "untung", "rugi",
}

STAKES = {
    # English
    "stop", "never", "wrong", "mistake", "mistakes", "cost", "costs", "lost",
    "lose", "losing", "broke", "broken", "failed", "failure", "fail",
    "nobody", "no", "not", "don't", "dont", "doesn't", "didn't", "can't",
    "won't", "quit", "quitting", "deleted", "killed", "kills", "kill",
    "replaced", "replaces", "cut", "beat", "free", "paid", "saved",
    "warning", "secret", "hidden", "truth", "lie", "lied", "scam",
    "without", "instead", "versus", "vs", "worst", "actually", "quietly",
    "before", "until", "unless", "problem", "risk", "regret", "wasted",
    "why", "ruined", "dying", "dead", "trap",
    # Indonesian
    "jangan", "berhenti", "rugi", "gratis", "hemat", "salah", "gagal",
    "rahasia", "bocor", "kena", "hilang", "habis", "boncos", "bangkrut",
    "bohong", "palsu", "bahaya", "peringatan", "nyesel", "menyesal",
    "dihapus", "diblokir", "ganti", "diganti", "bukan", "tanpa", "kecuali",
    "masalah", "risiko", "jebakan", "parah", "fatal", "hancur", "anjlok",
    "sepi", "kalah", "ternyata", "kenapa", "awas",
}

IMPERATIVES = {
    "stop", "don't", "dont", "never", "try", "watch", "fix", "avoid",
    "build", "make", "delete", "replace", "check", "steal",
    "jangan", "berhenti", "stop", "coba", "lihat", "cek", "ganti", "hapus",
    "pakai", "gunakan", "mulai", "buat", "bikin", "hindari", "awas",
}

DEALBREAKERS = [
    (CAPS_SHOUT_RE,
     "ALL CAPS shouting (3+ consecutive caps words). Triggers clickbait fatigue on Browse."),
    (HASHTAG_RE,
     "Hashtag in the title. YouTube displays up to 3 hashtags from the description above the title; keep them out of the title."),
    (EPISODE_PREFIX_RE,
     "Leading episode/part prefix ('Ep. 12 |', 'Part 1:'). Strangers skip titles that feel mid-series."),
    (EMPTY_HYPE_RE,
     "Empty hype phrase ('MUST WATCH', 'SHOCKING', 'GONE WRONG'). State the real stake or result instead."),
]


def clamp(n):
    return max(0.0, min(100.0, n))


def words(text):
    cleaned = re.sub(r"(?<=\d)[,.](?=\d)", "", text)
    return WORD_RE.findall(cleaned)


def load_formulas(path=TITLES_JSON):
    try:
        data = json.load(open(path, encoding="utf-8"))
    except Exception:
        return []
    by_id = {t["id"]: t for t in data.get("titles", [])}
    order = data.get("classify_order") or sorted(by_id)
    out = []
    for fid in order:
        item = by_id.get(fid)
        if item and item.get("match"):
            out.append((item["id"], item["name"], re.compile(item["match"], re.IGNORECASE)))
    return out


def classify_title(text, formulas):
    for fid, name, pat in formulas:
        if pat.search(text):
            return fid, name
    return None, "unclassified"


def check_length(text):
    chars = len(text.strip())
    if chars > 100:
        return 0.0, f"{chars} chars - exceeds YouTube's 100-char hard limit"
    if 40 <= chars <= 60:
        score = 100.0
    elif 30 <= chars < 40:
        score = 82.0 + (chars - 30) * 1.8
    elif chars < 30:
        score = clamp(35.0 + chars * 1.5)
    elif 61 <= chars <= 70:
        score = 100.0 - (chars - 60) * 1.8
    else:
        score = clamp(82.0 - (chars - 70) * 2.2)
    note = "ideal 40-60 before ~65-char mobile/Browse cut"
    if chars > 65:
        note = "clips around ~65 chars on mobile & Suggested"
    elif chars < 30:
        note = "short, make sure premise still lands"
    return clamp(score), f"{chars} / 100 chars ({note})"


def check_specificity(text):
    nums = [n.strip() for n in NUMBER_RE.findall(text) if n.strip()]
    years = YEAR_RE.findall(text)
    raw_words = [w for w in words(text) if len(w) >= 3 and w[0].isalpha()]
    cap_ratio = (
        sum(1 for w in raw_words[1:] if w[0].isupper()) / max(len(raw_words) - 1, 1)
        if len(raw_words) > 2
        else 0.0
    )
    # In Title Case ("How To Edit Audio Faster"), common words are capitalized
    # by style, not because they are proper nouns. Only trust generic capitalized
    # tokens as proper nouns when the title is mostly sentence case; otherwise
    # count acronyms, camelCase/brands, numbers, currency, and years.
    if cap_ratio > 0.55:
        propers = set(ACRONYM_BRAND_RE.findall(text))
    else:
        propers = (set(PROPER_RE.findall(text)) | set(ACRONYM_BRAND_RE.findall(text))) - {
            "How", "Why", "What", "The", "And", "For", "With"
        }
    low = [w.lower().strip("'’") for w in words(text)]
    spoken = [w for w in low if w in SPOKEN_NUMBERS or w in MONEY_WORDS]
    hits = len(nums) + len(propers) + len(spoken) + (1 if years and not nums else 0)
    score = 15.0 if hits == 0 else clamp(45.0 + hits * 28.0)
    found = nums[:2] + sorted(propers)[:2] + spoken[:2]
    detail = f"{hits} concrete marker(s)" + (
        f": {', '.join(found[:4])}" if found else " - no number, currency ($, Rp, rb, jt), or proper noun"
    )
    return score, detail


def check_stakes(text):
    low = [w.lower().strip("'’") for w in words(text)]
    markers = sorted({w for w in low if w in STAKES})
    if re.search(r"(?:\$|rp\.?)\s?\d", text, re.IGNORECASE):
        markers.append("price/cost")
    if "?" in text and "question/gap" not in markers:
        markers.append("curiosity question")
    n = len(markers)
    score = {0: 20.0, 1: 72.0}.get(n, 100.0)
    detail = f"{n} tension/curiosity marker(s)" + (
        f": {', '.join(markers[:4])}" if markers else " - flat statement, no tension or contrast"
    )
    return clamp(score), detail


def check_frontload(text):
    t = text.strip()
    if not t:
        return 0.0, "empty"
    penalty = 0
    weak_note = None
    if EPISODE_PREFIX_RE.search(t) or WEAK_PREFIX_RE.search(t):
        penalty = 35
        weak_note = "weak/cluttered prefix wastes the first 40 chars"

    payload_pos = None
    for m in re.finditer(r"[A-Za-z0-9$Rp%'’-]+", t):
        tok = m.group(0)
        low = tok.lower().strip("'’")
        is_payload = (
            low in STAKES
            or low in SPOKEN_NUMBERS
            or low in MONEY_WORDS
            or low in IMPERATIVES
            or bool(NUMBER_RE.match(tok))
            or (m.start() > 0 and bool(PROPER_RE.match(tok)))
        )
        if is_payload:
            payload_pos = m.start()
            break

    if payload_pos is None:
        base = 30.0
        where = "no clear hook payload found"
    elif payload_pos <= 22:
        base = 100.0
        where = f"hook lands at char {payload_pos + 1} (inside first 40 chars)"
    elif payload_pos < 40:
        base = 82.0
        where = f"hook lands at char {payload_pos + 1} (still inside first 40 chars)"
    else:
        base = 42.0
        where = f"hook buried at char {payload_pos + 1} (past 40-char front window)"

    detail = where + (f"; {weak_note}" if weak_note else "")
    return clamp(base - penalty), detail


def check_clarity(text):
    t = text.strip()
    score = 100.0
    issues = []

    if EPISODE_PREFIX_RE.search(t):
        score -= 30
        issues.append("episode/part prefix")
    if CAPS_SHOUT_RE.search(t):
        score -= 35
        issues.append("3+ ALL CAPS words")
    elif CAPS_PAIR_RE.search(t):
        score -= 15
        issues.append("2 consecutive ALL CAPS words")
    if HASHTAG_RE.search(t):
        score -= 30
        issues.append("hashtag in title")
    if EMPTY_HYPE_RE.search(t):
        score -= 25
        issues.append("empty hype")
    if t.count("|") > 1 or (t.count("[") + t.count("(")) > 1:
        score -= 15
        issues.append("divider/bracket clutter")
    if re.search(r"[!?]{2,}", t):
        score -= 12
        issues.append("repeated punctuation")

    wc = len(words(t))
    if wc > 14:
        score -= 14
        issues.append(f"{wc} words (wordy)")
    elif wc < 3:
        score -= 20
        issues.append("under 3 words")

    detail = "clean, scannable packaging" if not issues else "clutter: " + ", ".join(issues)
    return clamp(score), detail


CHECKS = ["LENGTH", "SPECIFICITY", "STAKES", "FRONTLOAD", "CLARITY"]


def run(text, formulas=None):
    t = text.strip()
    results = {
        "LENGTH": check_length(t),
        "SPECIFICITY": check_specificity(t),
        "STAKES": check_stakes(t),
        "FRONTLOAD": check_frontload(t),
        "CLARITY": check_clarity(t),
    }
    flags = [msg for pat, msg in DEALBREAKERS if pat.search(t)]
    if len(t) > 100:
        flags.append("Title exceeds YouTube's 100-character maximum.")
    scores = [results[c][0] for c in CHECKS]
    overall = clamp(statistics.mean(scores) * 0.6 + min(scores) * 0.4 - len(flags) * 15)
    verdict = (
        "STRONG"
        if overall >= 70 and min(scores) >= 55 and not flags
        else ("OK" if overall >= 50 else "WEAK")
    )
    fid, fname = classify_title(t, formulas or [])
    return results, overall, verdict, flags, fid, fname


def bar(score, width=24):
    filled = round(score / 100 * width)
    return "#" * filled + "." * (width - filled)


def render_one(text, results, overall, verdict, flags, fid, fname, out=sys.stdout):
    print("\nTITLE SCORE", file=out)
    print("=" * 66, file=out)
    print(f"  \"{text.strip()}\"", file=out)
    if fid:
        print(f"  Formula: #{fid} {fname}\n", file=out)
    else:
        print("  Formula: unclassified (custom shape)\n", file=out)
    for name in CHECKS:
        score, detail = results[name]
        print(f"  {name:<13} {bar(score)} {score:5.1f}", file=out)
        print(f"  {'':<13} {detail}", file=out)
    print("-" * 66, file=out)
    print(f"  {'TITLE SCORE':<13} {bar(overall)} {overall:5.1f}   {verdict}", file=out)
    for f in flags:
        print(f"\n  DEALBREAKER  {f}", file=out)
    if verdict != "STRONG":
        weakest = min(CHECKS, key=lambda c: results[c][0])
        print(f"\n  Weakest property: {weakest}. Fix that one and re-run.", file=out)
    print("", file=out)


def render_table(rows, out=sys.stdout):
    print("\nTITLE RANKING\n" + "=" * 78, file=out)
    for i, r in enumerate(rows, 1):
        mark = "->" if i == 1 else "  "
        title = r["title"] if len(r["title"]) <= 60 else r["title"][:57] + "..."
        ftag = f"#{r['formula_id']} {r['formula']}" if r["formula_id"] else "custom"
        print(f"{mark} {r['score']:5.1f} {r['verdict']:<7} {title}", file=out)
        print(
            f"        formula: {ftag} | weakest: {r['weakest']} "
            f"({r['checks'][r['weakest']]['score']:.0f})",
            file=out,
        )
        for f in r["flags"]:
            print(f"        dealbreaker: {f}", file=out)
    print("\nPair the top 2-3 with distinct thumbnail concepts and test.\n", file=out)


def main():
    ap = argparse.ArgumentParser(description="Score YouTube video titles on five packaging properties.")
    ap.add_argument("input", nargs="?", default="-", help="file with one title per line, or -")
    ap.add_argument("--title", help="score a single title on the command line")
    ap.add_argument("--formulas", default=TITLES_JSON, help="path to titles.json")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.title:
        lines = [args.title]
    else:
        raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
        lines = [l.strip() for l in raw.splitlines() if l.strip()]
    if not lines:
        print("nothing to score", file=sys.stderr)
        sys.exit(2)

    formulas = load_formulas(args.formulas)
    payload = []
    for line in lines:
        results, overall, verdict, flags, fid, fname = run(line, formulas)
        payload.append({
            "title": line,
            "chars": len(line),
            "formula_id": fid,
            "formula": fname,
            "checks": {k: {"score": round(v[0], 1), "detail": v[1]} for k, v in results.items()},
            "weakest": min(CHECKS, key=lambda c: results[c][0]),
            "flags": flags,
            "score": round(overall, 1),
            "verdict": verdict,
        })

    if args.json:
        print(json.dumps(payload if len(payload) > 1 else payload[0], indent=2, ensure_ascii=False))
    elif len(payload) == 1:
        results, overall, verdict, flags, fid, fname = run(lines[0], formulas)
        render_one(lines[0], results, overall, verdict, flags, fid, fname)
    else:
        render_table(sorted(payload, key=lambda r: -r["score"]))

    sys.exit(0 if max(p["score"] for p in payload) >= 70 else 1)


if __name__ == "__main__":
    main()
