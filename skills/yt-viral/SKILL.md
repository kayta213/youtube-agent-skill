---
name: yt-viral
description: >-
  Research what is actually breaking out in your YouTube niche right now - rank
  competitor long-form videos or Shorts by outlier multiple over channel median
  or subscribers, classify the winning title/hook formulas, and write swipe.md.
  Use when the user asks "what's going viral on YouTube", "find outlier videos",
  "reverse engineer competitor titles", "build my YouTube swipe file", or does
  not know what packaging works in their niche.
---

# yt-viral

Research before guessing. Run this monthly or before planning a new content
sprint so `yt-title`, `yt-short`, and `yt-plan` run on niche evidence instead of
generic priors.

One ranking tool lives in this folder and runs locally:

```bash
python3 swipe.py captured.tsv --out ~/.gemini/config/youtube/swipe.md
python3 swipe.py shorts.tsv --hooks ../yt-short/hooks.json --out ~/.gemini/config/youtube/swipe.md
python3 swipe.py captured.tsv --json
```

## Why outlier multiple beats raw view count

A 1.5M-subscriber channel pulling 200,000 views had an average upload. An
8,000-subscriber channel pulling 200,000 views (**25x outlier**) cracked
packaging that broke out to strangers on Browse and Suggested.

This skill ranks every collected upload by:

```
outlier_multiple = views / channel_recent_median   (or views / subscribers if median omitted)
```

Anything **>= 3x** is an actionable signal. **>= 10x** is gold. Under **1.5x**
is routine subscriber noise.

## Step 1: pick 6 to 12 benchmark channels

First read `~/.gemini/config/youtube/voice.md` or `~/.claude/youtube/voice.md`
(whichever exists) to confirm the user's niche, language, and proof assets.

Ask the user for 6 to 12 channels (or propose channels for approval):
- **4 direct peers** — same niche, similar language (EN or ID), 0.5x to 10x the
  user's size.
- **4 adjacent channels** — different topic, same target viewer (where breakout
  formats transfer early).
- **2-4 large category leaders** — for structural packaging patterns only,
  never for cadence or production budget.

## Step 2: collect public data cleanly (no scraping bots)

Use only manual reading, browser inspection at human speed, or explicit single
channel public checks the user runs themselves (e.g., YouTube channel page /
public playlist JSON via `yt-dlp --flat-playlist`).

**Non-negotiable rules:**
- **Never log into Google/YouTube on the user's behalf or ask for passwords.**
- **Never build background crawlers or automated high-volume scrapers.**
- **Copy the packaging mechanics, never the video.** Extract the title formula,
  thumbnail contrast pattern, and runtime — never plagiarize scripts or edits.

Build a tab-separated file (`captured.tsv`):

```tsv
channel	subscribers	median	views	title
@solobuilder	14000	4200	189000	I Replaced Photoshop With Photopea for 30 Days
@indiedevid	28000	6500	94000	Cara Aku Bikin SaaS Pertama Tanpa Ngoding Dari Nol
```

For Shorts, swap the final column header to `hook` (exact first spoken line or
on-screen hook) and pass `--hooks ../yt-short/hooks.json`.

## Step 3: rank, classify, and surface unclassified gold

Run `swipe.py`. It ranks rows by outlier multiple, names matching formulas from
`yt-title/titles.json` (or `yt-short/hooks.json`), scores packaging strength,
and compares the top third against the bottom third.

Pay close attention to **unclassified** outliers — those are recurring shapes
missing from `titles.json` / `hooks.json` that you can add for the user's niche.

## Step 4: turn outliers into the user's own angles

Report findings with sample-size honesty ("36 uploads across 8 channels"), name
the top 2-3 over-indexing formulas, and write **3 original packaged video
concepts** tailored to the user's own `voice.md` proof and numbers — never generic
"make a video like this" advice.

Save the markdown swipe file to `~/.gemini/config/youtube/swipe.md` (or
`~/.claude/youtube/swipe.md` if that is where the user keeps `voice.md`) so
`yt-title`, `yt-short`, and `yt-plan` read it automatically.
