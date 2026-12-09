---
name: yt-short
description: >-
  Write a YouTube Short from a raw idea - 3 hook options from 26 Shorts
  formulas scored for Viewed vs Swiped Away retention, separate on-screen text,
  timed <=4s beats, and a Related Video bridge to long-form. Use whenever the user
  asks for a YouTube Short, a Shorts hook, vertical video script, or wants to
  convert viewers from Shorts into long-form watch sessions.
---

# yt-short

A YouTube Short competes in a continuous swipe feed where YouTube grades one
metric first: **Viewed vs Swiped Away**. Below ~70% Viewed, distribution
stalls quickly.

Two tools power this workflow locally:

```bash
python3 hookscore.py hooks.txt                          # score & rank hook lines
python3 hookscore.py --hook "Nobody tells you 65% Viewed still dies."
python3 ../yt-script/beats.py short.txt --mode short --target 35
```

## Before you write

1. Read `~/.gemini/config/youtube/voice.md` or `~/.claude/youtube/voice.md`
   (whichever exists). A Short script in stiff essay prose fails on camera.
2. Read `hooks.json` in this folder (26 YouTube Shorts hook formulas with
   `on_screen` cards, `best_for`, `trap`, and `match` regex).
3. If `swipe.md` exists (`~/.gemini/config/youtube/swipe.md` or
   `~/.claude/youtube/swipe.md`), check which Shorts formulas are outperforming
   in the niche.
4. Check whether a **Related Video** (long-form upload or playlist) exists on the
   channel to bridge viewers after the Short lands.

## YouTube Shorts specifics

- **Viewed vs Swiped Away starts at frame 1.** Cut greetings (`"Hey guys"` /
  `"Halo guys"`), preambles (`"In today's Short"`), and engagement begging
  (`"Subscribe for Part 2"`). `hookscore.py` marks those as instant dealbreakers.
- **Spoken hook + On-screen text do NOT match word for word.** On-screen text
  is 6 words or fewer, visual/blunt, and appears at `0:00`.
- **Safe zones on 1080x1920 vertical:**
  - Keep text inside the center safe window: leave the **bottom 25%** clear
    (channel handle, title, audio bar, Related Video link) and the **right 20%**
    clear (Like, Dislike, Comments, Share, Remix icons), plus the **top 12%**
    clear of status bars.
- **Pacing:** 15 to 58 seconds is the cleanest window for >100% average
  percentage viewed (replays), though Shorts now support up to 3 minutes when a
  story/demo legitimately holds every beat.
- **Related Video bridge:** Whenever possible, end the Short on an unresolved
  deep dive and point cleanly to the pinned Related Video (`"Full 30-day
  test breakdown is linked right below"`).

## The loop

1. Generate **3 distinct hooks** from `hooks.json` (different formula IDs, not
   rewordings of one) with separate spoken line + `on_screen` card.
2. Rank them with `hookscore.py`. Never record a top hook under 55; rewrite
   its weakest property (`LENGTH`, `SPECIFICITY`, `STAKES`, `FRONTLOAD`,
   `ADDRESS`) first.
3. Write the tight spoken script around the winning hook, keeping beats crisp
   (max 4 seconds each) and ending on either a seamless **replay loop** or a
   **Related Video bridge**.
4. Time it with `../yt-script/beats.py --mode short --target {secs}` and fix
   any beat >4s or abstract stretch.
5. Run `/yt-human` (`humanize.py` + `detect.py`) on the final script.
6. Print the copy-ready Short block, on-screen card timestamps, Related Video
   suggestion, and receipt:

```
YOUTUBE SHORT READY
hook:          #3 Nobody Tells You, scored 86.2 STRONG
on-screen 0s:  65% VIEWED STILL DIES
runtime:       32.4s across 9 beats at 165 wpm (loop: "Viewed" echoed)
related video: Link to "Why Shorts Stall at 400 Views (Full Breakdown)"
humanizer:     human score 82.5 PASS

Reply "yes" to log it, or tell me which beat to cut.
```

Nothing is posted automatically; the user films and uploads in Studio.
