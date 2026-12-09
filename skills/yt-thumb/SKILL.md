---
name: yt-thumb
description: >-
  Design YouTube thumbnail briefs paired to the title - enforcing max 4 words on
  screen, zero title duplication, max 3 visual focal elements, 36px mobile
  legibility, and YouTube Test & Compare (3-variant A/B/C) concepts. Use when
  the user asks for "thumbnail ideas", "thumbnail text", "Test & Compare",
  "A/B test thumbnails", or has a title and needs the visual half of the package.
---

# yt-thumb

A YouTube thumbnail is not graphic design for a 27-inch monitor. It is a
postage stamp competing against 15 other images on a phone screen in half a
second.

## Before you design

1. Read `~/.gemini/config/youtube/voice.md` or `~/.claude/youtube/voice.md`
   (whichever exists) for the user's visual rules: face vs faceless, color
   palette, camera/screen style, and words-on-thumbnail cap.
2. Require the **candidate title** (from `/yt-title`) first. You cannot design a
   thumbnail without knowing what the title already says.

## Non-negotiable Thumbnail + Title rules

- **NEVER repeat the title verbatim on the thumbnail.** If the title says `"I
  Tested 11 AI Note Apps"`, putting `11 AI NOTE APPS TESTED` on the image wastes
  half your persuasion budget. The thumbnail must show the **second half**
  (e.g., 10 blurred grey icons + 1 glowing green icon and `ONLY 1 WORKS`).
- **Max 4 words on the thumbnail** (0 to 3 bold sans-serif words is better).
  Anything over 4 words fails the glance test on mobile.
- **Max 3 visual focal elements.** Example: (1) subject face or main product,
  (2) single high-contrast proof prop/arrow/chart, (3) <=4-word text card. Four
  or more objects turn into mud.
- **Mobile 36px / squint test.** Shrink the layout mentally to ~168x94px (or
  tiny Suggested rail size). Can a stranger immediately identify the focal
  object and read every word without squinting?
- **Keep the bottom-right corner clear.** YouTube stamps the video duration
  badge (`14:22`) in the bottom-right corner on every surface. Never put text,
  prices, or critical faces there.
- **Specs:** 1280x720 (16:9), minimum width 640px, under 2MB, JPG or PNG.
- **For Shorts:** YouTube lets creators pick a custom frame (or upload via
  mobile app flow). Pick a clean mid-motion frame with high contrast and
  readable large text safely inside the center zone away from the bottom title.

## YouTube Test & Compare (3-variant A/B/C workflow)

YouTube Studio's native **Test & Compare** splits impressions across up to **3
thumbnails** and picks the winner by **Watch Time Share** (not raw CTR alone).
That protects you from clickbait thumbnails that earn clicks and cause 0:15
abandonment.

Never waste all 3 slots on tiny tweaks (red arrow vs yellow arrow). Build **3
genuinely different visual hypotheses**:

1. **Concept A - Human Emotion / Reaction + Prop**
   - Face close-up or expressive hands holding/pointing at one clear object.
   - Strong when trust, surprise, or a personal mistake drives the click.
2. **Concept B - Visual Proof / Before-After / Real UI**
   - Zero face or tiny corner cutout; full canvas shows the dramatic result,
     Studio graph, split before/after, or side-by-side price tags.
   - Strong when proof, savings, or speed sells the video.
3. **Concept C - Minimalist Contrast / Diagram / Curiosity Zoom**
   - Extreme simplicity: dark/clean background, one macro-zoomed detail or
     3-word contrarian phrase, red X or green circle.
   - Cuts through noisy, over-saturated competitor feeds.

## Output format

Deliver a clean shoot-and-design brief for all 3 Test & Compare variants, verify
no line repeats the title, and flag any missing real asset (`{{your screenshot}}`):

```
THUMBNAIL BRIEF (Test & Compare A/B/C)
Paired Title: "I Replaced Photoshop With Photopea for 30 Days" (47 chars)

VARIANT A (Visual Proof / Swap)
  Focal 1: Photopea browser canvas mid-edit (left/center, crisp high contrast)
  Focal 2: Crushed/trashed Adobe icon on right
  Text:    $0 vs $22/MO (3 tokens, top-left, yellow/white bold sans)
  Safe:    Bottom-right clear for timestamp badge
  Check:   3 elements | 3 words | zero title overlap | readable at 36px height

VARIANT B (Before / After Export)
  Focal 1: Split 50/50 high-res thumbnail mockup (left labelled $22, right $0)
  Focal 2: Single subtle check vs question mark
  Text:    SAME QUALITY? (2 words, top-center)
  Safe:    Bottom-right clear

VARIANT C (Creator + Receipt)
  Focal 1: Tight shoulder-up portrait looking left with skeptical brow
  Focal 2: Bank/billing line showing -$264/yr crossed out
  Text:    CANCELLED (1 word, bright red/white)
  Safe:    Bottom-right clear

Shoot/export note: preview all 3 at 10% browser zoom against 5 competitor
thumbnails in your niche before uploading to Studio Test & Compare.
```

Nothing is generated or uploaded automatically; the user creates and uploads the
3 images in YouTube Studio.
