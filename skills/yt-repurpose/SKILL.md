---
name: yt-repurpose
description: >-
  Repurpose content cleanly for YouTube in two directions - (A) cut one long
  YouTube video into 4-6 standalone Shorts plus 2 Community posts linked via
  Related Video, or (B) turn a podcast, livestream, blog post, or newsletter into
  a packaged long-form YouTube video + beat outline. Use when the user pastes a
  transcript/article and says "repurpose this" or "turn this into Shorts".
---

# yt-repurpose

One strong 15-minute video or deep article contains four to six standalone
pieces. Cutting a long video randomly into 45-second middle chunks fails because
clip openers make no sense out of context.

## Before you extract

1. Read `~/.gemini/config/youtube/voice.md` or `~/.claude/youtube/voice.md`
   (whichever exists).
2. Read the **entire** source transcript, blog post, podcast, or script first.
   Ask for timestamps if the source is an already-edited YouTube video so clips
   reference real moments.

## Step 1: extract raw material (never summarize)

Scan the source and list counts across six atomic buckets before pitching
formats:

- **Claims:** contrarian or debatable single-sentence takes
- **Numbers:** real costs, time savings, benchmarks, test counts
- **Stories:** specific moments with a conflict and concrete outcome
- **Mechanisms:** repeatable `"how this works step-by-step"` segments
- **Mistakes:** candid failures or wasted spend
- **Quotable lines:** punchy sentences ready for text/Community posts

If the source yields fewer than 4 solid standalone extracts, say plainly that it
is thin instead of padding weak clips.

## Choose Flow A or Flow B

### Flow A: Long YouTube Video -> 4-6 Standalone Shorts + 2 Community Posts

Every extracted Short **must stand 100% alone**. Never open with `"As I said
earlier in today's video..."` or `"Part 3 of my podcast"`.

For each Short:
- Pick a distinct hook formula from `../yt-short/hooks.json` (do not repeat the
  same formula across 5 Shorts from one video).
- Write a **fresh 3-second spoken hook** if the raw long-form moment started
  mid-thought (they can record a 3s bridge intro or overlay a crisp hook card
  over the exact clip timestamp!).
- Specify the **Related Video bridge** pointing right back to the parent Long
  video (`"Full breakdown linked right below"`).

Plus **2 Community Tab posts** (`/yt-community`):
- 1 Quiz or Contrarian Poll anchored in the video's strongest number/claim.
- 1 Visual/Screenshot Teaser driving back-catalog clicks to the long upload.

### Flow B: Podcast / Newsletter / Blog / Call -> Long YouTube Video Package

Isolate the **single highest-stakes premise** in the asset (do not cram an
entire 8,000-word newsletter into one messy video):
- Propose **3 Title options** scored via `../yt-title/titlescore.py`.
- Design the paired **Thumbnail brief** (`/yt-thumb`).
- Map the **30-second intro hook + beat outline with re-hooks every 60-90s**
  ready for `../yt-script/beats.py --mode long`.

## Staged output (never dump 6 finished scripts at once)

Print the extraction inventory and complete repurpose map first. Draft finished
scripts **one at a time** on request (each scored via `hookscore.py` /
`beats.py` and cleaned via `/yt-human`):

```
SOURCE: "Why We Killed Paid Ads for 90 Days" (18:40 video, 2,900 words)

EXTRACTED: 4 claims, 6 numbers, 2 stories, 3 mechanisms, 2 mistakes

REPURPOSE MAP (Flow A -> Shorts Feeder + Community)
  SHORT 1  #1  Cost Confession   02:14 clip + fresh 2.5s hook -> Related: Parent Video
  SHORT 2  #5  Time Collapse     06:40 clip (4 hrs -> 18 mins) -> Related: Parent Video
  SHORT 3  #2  Negative Command  09:55 clip ("Stop boosting posts") -> Related: Parent Video
  SHORT 4  #13 Before & After    14:05 dashboard reveal -> Related: Parent Video
  COMM 1   Quiz Post             "What % of our trial signups came from $0 organic?"
  COMM 2   Image Teaser          Screenshot of 90-day attribution sheet + watch link

Reply "write Short 1" or "write Community 1" to draft and score it next.
```

Nothing is cut, rendered, or uploaded automatically.
