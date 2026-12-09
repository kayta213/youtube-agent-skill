---
name: yt-desc
description: >-
  Write and lint a YouTube video or Shorts description - checking the 5,000-char
  cap, the ~150-char above-the-fold preview before "...more", clickable links
  above the fold, valid 0:00+ chapter timestamps, search keywords, single CTA,
  and <=3 hashtags. Use when the user asks to write or check a YouTube
  description, chapters, timestamps, or tags/hashtags.
---

# yt-desc

Unlike Instagram or TikTok, **links in YouTube descriptions ARE clickable**,
descriptions are indexed heavily for YouTube + Google Search, and properly
formatted timestamps unlock clickable **Video Chapters** (key moments in Google
and YouTube scrub bars).

One linter lives in this folder and runs locally:

```bash
python3 description.py desc.txt
python3 description.py desc.txt --keywords "youtube script,video chapters"
python3 description.py short_desc.txt --short --json
```

## Before you write

1. Read `~/.gemini/config/youtube/voice.md` or `~/.claude/youtube/voice.md`
   (whichever exists) to pull the exact primary destination URL (`https://...`),
   channel offers, and tone.
2. Confirm the **video title**, whether it is **Long-form** or a **Short**, the
   exact **chapters/timestamps** (only write timestamps from real edited cuts or
   leave `{{00:00}}` placeholders if unedited — never guess fake timestamps),
   and 2-3 **YouTube search terms**.

## Description architecture (Long-form)

```
ABOVE THE FOLD (first ~150 chars before "...more")
  Line 1: One crisp sentence reinforcing the payoff with your main search phrase.
  Line 2: Primary clickable https:// URL (free kit, newsletter, or next video).
          Never write "link in bio" on YouTube.

BELOW THE FOLD
  1 short paragraph expanding context naturally for YouTube Search.

  CHAPTERS (strictly validated by YouTube):
  0:00 Hook & real test setup
  0:32 Why the old method fails
  2:15 Step-by-step fix
  ...

  RESOURCES / MENTIONS (only tools actually shown in the video)
  DISCLOSURE (if affiliate links or paid sponsor: state plainly + check Studio's
              "Contains paid promotion" toggle)

  HASHTAGS: 0 to 3 topic tags max at the bottom (YouTube shows up to the first
            3 above your title; 16+ causes YouTube to ignore all tags).
```

## Description rules for Shorts (`--short`)

Shorts viewers rarely expand descriptions while swiping, so keep it crisp:
1. One plain 1-sentence search summary + primary link (or point them to the
   **Related Video** link directly on the Short player).
2. Up to 3 specific topic hashtags (skip walls like `#viral #fyp #shorts`).

## Chapter timestamp rules enforced by `description.py`

YouTube refuses to generate Chapters unless **all four** hold true:
1. First chapter timestamp starts at **`0:00` or `00:00`**.
2. At least **3 chapters** exist.
3. Timestamps are **strictly ascending** (no duplicates or backwards jumps).
4. Every chapter is **at least 10 seconds long**.

## The workflow

1. Draft the description using natural spoken search phrases (no keyword
   stuffing walls).
2. Run `/yt-human` (`humanize.py` + `detect.py`) to clear AI filler.
3. Run `description.py desc.txt --keywords "term 1,term 2"` (adding `--short` if
   it is a Short). Inspect the `WHAT VIEWERS SEE BEFORE "...more"` box!
4. Fix every `FAIL` and decide on every `WARN` out loud (e.g., if chapters are
   placeholders awaiting final edit timecodes).
5. Print the copy-ready description plus the receipt:

```
DESCRIPTION READY
length:      612 / 5,000 chars
above fold:  138 / 150 chars (summary + primary https:// link visible before ...more)
chapters:    5 valid timestamps starting at 0:00 (all >= 10s)
hashtags:    3 topic tags
search:      2/2 target phrases present (1 above the fold)
linter:      READY
```

Nothing is uploaded automatically; the user pastes it into YouTube Studio.
