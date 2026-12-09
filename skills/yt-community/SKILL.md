---
name: yt-community
description: >-
  Write YouTube Community Tab posts - topic-validation polls, A/B image polls,
  quizzes, behind-the-scenes image teasers, and back-catalog video resurfaces.
  Use when the user asks for "YouTube community post", "poll idea", "validate a
  video topic", or wants to warm up inactive subscribers between uploads.
---

# yt-community

The YouTube Community Tab is one of the highest-ROI surfaces on the platform
because YouTube pushes Community posts onto the **Home feed** of both
subscribers AND casual non-subscriber viewers who recently watched your videos.

Instead of spending 15 hours filming a video nobody wants, use a Community poll
to test the packaging first.

## Before you write

1. Read `~/.gemini/config/youtube/voice.md` or `~/.claude/youtube/voice.md`
   (whichever exists).
2. Check `~/.gemini/config/youtube/plan.md` or `log.md` if available so posts
   align with upcoming long-form videos or active catalog assets.

## The five Community Tab formats that earn Home-feed impressions

| format | when to use | why it works |
| --- | --- | --- |
| **Topic / Title Validation Poll** | before scripting next week's long video | tells you which of 3 premises gets genuine demand before you record |
| **Image Poll** | comparing 2 setups, UI mocks, or thumbnail visual concepts | image polls earn noticeably stronger Home-feed click engagement than text-only polls |
| **Quiz Post** | busting a widespread misconception in your niche | viewers tap to see if they got it right; reveal the answer + link your full video in the explanation note |
| **Behind-the-Scenes Image Teaser** | mid-experiment or mid-build before upload day | raw desk photo or real Studio metric builds anticipation and pre-sells the premiere |
| **Back-Catalog Resurface** | when news/season makes an older high-retention video relevant again | revives evergreen watch hours with a direct watch link + sharp why-now sentence |

## Writing rules

- **Keep post copy under 2-3 crisp lines** so the poll options or image stay
  above the scroll on mobile Home feed.
- **No filler intros** ("Hey YouTube fam, quick question!"). Start straight on
  the concrete tension or choice.
- **Poll options must be concrete and mutually exclusive** (max 4 options, 1-6
  words each, not overlapping choices).
- **Never attach fake clickbait claims or invented numbers.** Use `{{your
  number}}` if proof is missing.
- **Run every draft through `/yt-human`** before showing it.

## Output

Provide 2-3 Community post options suited to the user's current week (e.g., 1
topic-validation poll + 1 quiz or image teaser), each copy-ready with visual
instruction and next-step bridge:

```
COMMUNITY POSTS READY

[1 · Topic Validation Poll — run 5 days before filming]
Text:
Testing two builds next week and only filming one from scratch.
Which bottleneck costs you more hours right now?

Options:
- Cleaning AI script drafts before recording
- Designing 3 thumbnails that don't repeat titles
- Chopping 10-min videos into standalone Shorts
- Debugging why CTR drops below 4%

Follow-up: Top vote becomes next Tuesday's video. Reply to the winner
thread with the exact link once live.

[2 · Quiz Post — bridges to existing video]
Question: YouTube Test & Compare picks your winning thumbnail using which metric?
A) Highest 24-hour CTR
B) Highest Watch Time Share  [CORRECT]
C) Highest average view count
D) Most subscriber clicks

Explanation note (revealed after tap):
Watch Time Share wins, not raw CTR. Clickbait that makes viewers bail at
0:15 loses the test automatically. Full breakdown: {{your video URL}}
```

Nothing is posted automatically; the user publishes from YouTube Studio ->
Posts.
