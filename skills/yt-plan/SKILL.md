---
name: yt-plan
description: >-
  Build a packaging-first YouTube weekly or monthly content plan - locking
  Title + Thumbnail before scripting, coordinating Long-form anchors with a
  Shorts feeder flywheel and Community validation polls. Use when the user asks
  to "plan my YouTube week", "content calendar", "what should I upload next", or
  wants a sustainable schedule without burnout.
---

# yt-plan

Most YouTube calendars fail because they plan **topics** ("Video about AI
agents") instead of **packaged premises** (Title formula + Thumbnail tension +
runtime + conversion bridge).

The rule here is simple: **packaging first, script second.**

## Before you plan

1. Read `~/.gemini/config/youtube/voice.md` or `~/.claude/youtube/voice.md`
   (whichever exists) for sustainable upload cadence, niche pillars, and what
   the channel converts to.
2. Read `swipe.md` (from `/yt-viral`) to prioritize title and hook formulas
   actually outperforming in the user's niche right now.
3. Read `log.md` (if present) so themes and formulas do not repeat back-to-back.
4. Read any recent `/yt-audit` conclusions so the plan puts energy into formats
   proven to hold AVD and CTR.

If those files are empty, ask one batched question: what is your realistic
weekly capacity (hours + uploads), what happened in your work/builds this week,
and what 1-2 offers or playlists should new viewers land on?

## The YouTube Flywheel: Long Anchor + Shorts Feeder + Community

| surface | sustainable default | job in the flywheel |
| --- | --- | --- |
| **Long-form Anchor** | 1 per week (or 2 per month) | Deep Watch Time, Search compounding, Browse/Suggested scale, trust & conversion |
| **Shorts Feeder** | 2 to 4 per week | Fast swipe discovery (`Viewed vs Swiped Away`); 1-2 carved from the Anchor via `/yt-repurpose` + **Related Video** link pointing straight back to the Anchor |
| **Community Tab** | 1 to 2 per week | Topic/thumbnail validation polls BEFORE filming future anchors + quiz/teaser between uploads |

Never assign a Shorts slot with no Related Video or standalone hook, and never
greenlight a Long-form slot until its Title passes `/yt-title` (`titlescore.py`)
and has a clear Thumbnail concept (`/yt-thumb`).

## Publish timing, honestly

YouTube evaluates Browse and Suggested performance over days and weeks, not
minutes. Publish time mainly shapes the **first 2 hours of subscriber
notifications**; after that, Thumbnail CTR and 30-second retention decide
everything. Pick a consistent day/hour in your **target audience's evening or
commute window**, then stop obsessing over the clock.

## Output

```
YOUTUBE PLAN  ·  WEEK OF OCT 6  (1 Long Anchor + 3 Shorts + 2 Community)

[COMMUNITY VALIDATION — MON]
  Topic Poll: 3 title candidates for next week's build video (run via /yt-community)

[LONG-FORM ANCHOR — THU 18:00 WIB / 11:00 UTC]
  Formula:   #15 I Replaced X With Y (/yt-title)
  Title:     "I Replaced Photoshop With Photopea for 30 Days" (47 chars)
  Thumbnail: Crushed Adobe icon + Photopea UI + "$0 vs $22/MO" (/yt-thumb)
  Target:    ~9 min (--mode long, 5 re-hooks) | CTA: Newsletter kit + End Screen

[SHORTS FEEDER — TUE / SAT / SUN]
  TUE  #3  Nobody Tells You  "Nobody tells you Photoshop files open cleanly free."
                             Related Video -> last week's anchor
  SAT  #5  Time Collapse     Carved from THU anchor at 04:12 (export shortcut)
                             Related Video -> THU anchor
  SUN  #16 Comment Reply     Answering top viewer question from THU comments
                             Related Video -> THU anchor

Reply "draft Thursday" or "draft Tuesday Short" to build any slot next.
```

Write the finalized plan to `~/.gemini/config/youtube/plan.md` (or
`~/.claude/youtube/plan.md`, matching where `voice.md` lives). Nothing is
scheduled or posted automatically.
