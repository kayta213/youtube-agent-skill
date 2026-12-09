---
name: yt-human
description: >-
  Strip the AI fingerprint out of YouTube scripts, titles, descriptions,
  Community posts, and replies - removing invisible characters, em-dash clutter,
  stock AI vocabulary, and YouTube boilerplate ("hey guys welcome back to my
  channel", "without further ado", "smash that like button"), then scoring via
  a 5-check panel. Use before showing any draft to the user or whenever the user
  says "humanize", "de-slop this", or "make this sound spoken".
---

# yt-human

Two local scripts live in this folder and actually execute on your text:

```bash
python3 humanize.py draft.txt --report
python3 humanize.py draft.txt -o clean.txt
python3 detect.py draft.txt
python3 detect.py before.txt after.txt
```

Both read `slop.json`: **18 invisible Unicode classes**, **11 typographic
substitutions**, the core English slop lexicon, and a dedicated **YouTube +
English/Indonesian boilerplate block** (`"hey guys welcome back to my
channel"`, `"without further ado"`, `"let's dive right in"`, `"smash that like
button"`, `"like comment and subscribe"`, `"hit the notification bell"`, `"drop a
comment down below"`, `"before we get started"`, `"don't forget to subscribe"`,
`"halo guys kembali lagi di channel aku"`, `"tanpa basa-basi lagi"`, plus 17
structural tells).

Edit `slop.json` freely if the user has signature phrases you want preserved,
and read `~/.gemini/config/youtube/voice.md` or `~/.claude/youtube/voice.md`
(whichever exists) so you do not strip intentional catchphrases.

## Why humanizing matters differently on YouTube

On camera and mic, listeners hear synthetic phrasing within **two seconds**. A
viewer tolerates clunky writing in an article longer than they tolerate a
creator reading `"In today's fast-paced digital landscape, let's delve into..."`
on a microphone. Slop in a spoken script destroys your 30-second intro retention.

## What `humanize.py` removes automatically

1. **Invisible characters.** Zero-width spaces, joiners, word joiners, soft
   hyphens, BOMs, Unicode tag smuggling (`U+E0000-U+E007F`), narrow/non-breaking
   spaces, and any other `Cf` format character.
2. **Typography.** Em dashes (`—` -> `, `), en dashes (`–` -> `-`), curly
   quotes (`‘’“”`), horizontal ellipses (`…`), bullets, and orphaned punctuation
   left behind after phrase deletions.
3. **Stock slop & YouTube boilerplate.** Replaces corporate/LLM words (`delve`,
   `leverage`, `robust`, `seamless`, `crucial`, `tapestry`) and strips YouTube
   clutter (`hey guys welcome back to my channel`, `without further ado`, `smash
   that like button`, `before we get started`, `don't forget to subscribe`, etc.)
   while preserving URLs untouched.

## What gets flagged (NOT auto-rewritten)

Structural patterns require editorial judgement, so `humanize.py --report` and
`detect.py` flag them for you to rewrite by hand:

- YouTube greeting openers (`"Hey guys..."`, `"Halo guys..."`)
- Video preambles (`"In today's video I'm going to show you..."`)
- Subscribe/bell begging (`"Smash that like button..."`, `"Jangan lupa subscribe"`)
- End-screen goodbye cues (`"Thanks so much for watching"`, `"See you in the next one"`)
- `"It's not just X, it's Y"` / `"Not only X but also Y"` reversals
- Rule-of-three triads and uniform sentence lengths
- Hashtag walls (4+) and emoji bullet lists

## The five checks in `detect.py` (EN + ID aware)

| check | what it measures |
| --- | --- |
| **BURSTINESS** | sentence-length variation (humans mix short punchy lines and longer thoughts) |
| **SPECIFICITY** | numbers, currency (`$`, `Rp`, `rb`, `jt`), and proper nouns per 100 words |
| **SLOP DENSITY** | `slop.json` hits per 100 words |
| **FINGERPRINT** | invisible characters, em dashes, curly quotes, ellipsis, non-breaking spaces |
| **VOICE** | spoken contractions / Indonesian conversational particles (`gak`, `udah`, `aja`, `sih`), pronouns (`you`, `kamu`, `aku`), and structural tells |

Weighted score: `mean(5 checks) * 0.6 + min(5 checks) * 0.4`. PASS requires
`>= 70` overall and no single check under `55`.

## Honest disclosure

`detect.py` runs five local text heuristics completely offline on your machine.
It is **not** GPTZero, Originality, Turnitin, or Copyleaks, calls zero external
APIs, and cannot guarantee third-party detector scores. Never claim a draft is
"undetectable".

## Order of operations

1. Run `python3 humanize.py draft.txt -o clean.txt --report`
2. Rewrite every structural tell flagged in section 4 of the report by hand.
3. Run `python3 detect.py draft.txt clean.txt` to confirm the before/after delta.
4. Repeat if `verdict` is not `PASS`, fixing the named weakest signal first.
5. Present the cleaned text and score together.
