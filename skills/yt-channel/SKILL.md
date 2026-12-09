---
name: yt-channel
description: >-
  Score a YouTube channel out of 100 against a 12-part rubric - 2560x1440 banner
  safe zone, searchable name & handle, 36px avatar legibility, new-visitor
  trailer vs returning spotlight, homepage shelves, binge playlists, last-9
  thumbnails, About + links, Shorts-to-Long bridge, cadence, pinned comment, and
  end-screen hygiene. Use when the user asks to audit, fix, or optimize their
  YouTube channel page.
---

# yt-channel

Viewers rarely arrive at your YouTube homepage from nowhere. They watch **one
video or Short**, tap your channel icon out of curiosity, and spend **five
seconds** deciding whether to watch a second video and hit Subscribe.

Your channel page is a **binge-session router and conversion screen**, not a
chronological archive.

## Before you score

1. Read `rubric.json` in this folder (12 items totaling **100 points**).
2. Read `~/.gemini/config/youtube/voice.md` or `~/.claude/youtube/voice.md`
   (whichever exists).
3. Ask the user to paste or screenshot:
   - Channel name, `@handle`, and About description + links
   - Desktop/mobile banner screenshot
   - Homepage layout (Trailer / Returning Spotlight + Shelves)
   - Videos tab showing the **last 9 thumbnails & titles**
   - Playlist list and 2-3 recent Shorts / Long-form endings (End Screen & Pinned
     Comment setup)

Never log into YouTube Studio on the user's behalf.

## Score honestly first

Score every item in `rubric.json` from 0 to full marks and print the breakdown.
Most unoptimized channels score between **35 and 55 out of 100**. Inflated
scores waste everyone's time.

```
CHANNEL SCORE  46/100

  banner_safe_zone       3/10   text clipped on mobile outside 1546x423 center box
  trailer_vs_spotlight   2/10   same 2-year-old video for both new & returning viewers
  homepage_shelves       4/10   only default Uploads shelf, zero curated rows
  binge_playlists        3/10   playlists named "Misc" and "2024", not outcomes
  last_9_thumbnails      5/10   6 of 9 repeat the exact video title on the thumbnail
  shorts_to_long_bridge  0/8    0 of last 10 Shorts link to a Related Video
  ...
```

## Rewrite & fix in descending order of points lost

Fix the highest-leverage items first, providing **copy-ready blocks** the user
can paste directly into YouTube Studio -> Customization:

1. **Banner copy & safe-zone layout (2560x1440 total / 1546x423 center safe).**
   Keep all typography and logos inside the middle `1546x423` band so TV,
   desktop, and phone screens never crop words off. Give 3 short, crisp banner
   promise lines (plus realistic upload cadence).
2. **Homepage Shelves & Binge Playlists.** Group videos into 3-5 outcome-based
   playlists (`Start Here`, `{Core Skill} Deep Dives`, `Real Tests & Audits`)
   and order shelves so a new visitor immediately sees your best 3 starting
   points right below the Trailer.
3. **New-visitor Trailer vs Returning Spotlight.** Write a tight 45-second
   Trailer script (proof + who this helps + what to watch first) and specify
   which flagship recent upload belongs in the Returning Subscriber slot.
4. **Channel Name, `@handle`, About first 100 chars, & Links.** Ensure the
   opening 100 characters of About clearly state who the channel serves and point
   to one primary link + business email.
5. **Shorts-to-Long Related Video & End-Screen hygiene.** Establish the exact
   Related Video mapping for Shorts and a reusable 15-second spoken End Screen
   handoff template.

Run all written copy (`About`, banner tagline, trailer script) through
`/yt-human` before showing it. Re-score honestly after the text fixes, and state
clearly what points require visual/production updates (e.g., re-designing the
last 9 thumbnails or exporting new banners).

Nothing is saved to YouTube automatically; the user applies the changes in
Studio.
