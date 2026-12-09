---
name: yt-script
description: >-
  Write and time a YouTube long-form script or Shorts script with beat sheets -
  checking the critical 30-second intro hook & payoff promise, re-hooks every
  60-90 seconds for long-form, or 3s hook / 4s beats / replay loop for Shorts.
  Use whenever the user wants a YouTube script, video outline, intro hook, or
  wants to time a draft before recording.
---

# yt-script

YouTube scripts live or die on two checkpoints: the **first 30 seconds** (where
YouTube Studio shows whether Title + Thumbnail aligned with the opening) and
**pacing across the middle** (re-hooks every 60-90 seconds before viewer
attention drifts).

One timing tool lives in this folder and it runs in both modes:

```bash
python3 beats.py script.txt --mode long --target 480     # 8-min video at 150 wpm
python3 beats.py short.txt --mode short --target 35      # 35s Short at 165 wpm
python3 beats.py script.txt --wpm 145 --json
```

## Before you write

1. Read `~/.gemini/config/youtube/voice.md` or `~/.claude/youtube/voice.md`
   (whichever exists). Spoken scripts fail fast when written in essay prose.
   Match their real pace (`--wpm`), phrasing, language (EN/ID), and AdSense
   suitability rules. If missing, ask for 3 video transcripts and build it.
2. Lock **Title + Thumbnail first** (via `/yt-title` and `/yt-thumb`). Never
   write a cold intro without knowing the exact promise the viewer clicked on.
3. If `~/.gemini/config/youtube/swipe.md` or `~/.claude/youtube/swipe.md`
   exists, check what lengths and angles are outperforming in the niche.
4. Never fabricate stats, client outcomes, or test budgets. Put `{{your number}}`
   where proof is needed and ask the user for it.

## Long-form structure (`--mode long`, default 150 wpm)

```
0:00 - 0:30   INTRO HOOK & PAYOFF   Confirm the exact click promise immediately.
                                    Zero "Hey guys, welcome back to my channel."
                                    Give concrete proof/stakes + tell them what
                                    the video proves or fixes by the end.
0:30 - ...    VALUE BEATS           Escalating steps, demos, or story scenes.
                                    Insert a [RE-HOOK] / pattern interrupt every
                                    60-90 seconds (new question, contrast turn,
                                    screen proof, or mini-cliffhanger).
FINAL 15-20s  END-SCREEN BRIDGE     NO "Thanks for watching" or "In conclusion."
                                    Those trigger instant click-off before your
                                    End Screen loads. Pivot straight into the
                                    next related problem -> "Watch this next..."
```

## Shorts structure (`--mode short`, default 165 wpm)

```
0:00 - 0:03   SWIPE-STOP HOOK       Under 3 seconds (~8 words max). Spoken line
                                    plus separate <=6 word on-screen card.
0:03 - ...    TIGHT VISUAL BEATS    Max 4 seconds per beat. Visual/frame change
                                    every beat. Concrete markers every 2-3 beats.
FINAL LINE    LOOP + RELATED LINK   Echo beat 1 for replay, or bridge straight to
                                    the Related Video on your channel.
```

## The workflow

1. Confirm **mode** (`long` vs `short`), target runtime, and the locked
   **Title + Thumbnail** promise.
2. Draft the **first 30 seconds** (long) or **first 3 seconds** (Short) first
   and verify it directly pays off the click without greeting preamble.
3. Write the full spoken script in natural sentences (short/medium/long rhythm,
   contractions or natural Indonesian spoken markers, visual cues like `[B-ROLL]`
   or `[RE-HOOK]`).
4. Run `beats.py` on the draft:
   ```bash
   python3 beats.py draft.txt --mode long --target 480
   ```
   Fix every flag: missing payoff in 0:00-0:30, gaps >90s without a re-hook,
   abstract runs with zero numbers/names, or wrap-up cues that kill End Screens.
5. Run `/yt-human` (`humanize.py` + `detect.py`) so every spoken line reads like
   a human talking rather than an LLM essay.
6. Print the clean script block, visual/B-roll notes, and the receipt:

```
SCRIPT READY (LONG-FORM)
title lock:  "I Replaced Photoshop With Photopea for 30 Days"
runtime:     ~7:42 (1,155 words at 150 wpm, target 480s)
30s intro:   PASS - 2 concrete markers, payoff promised at 0:18
re-hooks:    6 pattern interrupts (avg every 72s)
humanizer:   human score 84.2 PASS
next:        run /yt-desc for description + chapters

Reply "yes" to log this upload plan, or tell me which beat to tighten.
```

Nothing is published; on "yes", append title, target length, and date to
`~/.gemini/config/youtube/log.md` (or `~/.claude/youtube/log.md`).
