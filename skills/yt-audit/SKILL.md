---
name: yt-audit
description: >-
  Post-mortem on your YouTube Studio analytics - diagnosing Browse/Suggested
  CTR vs Average View Duration (2x2 matrix), 30-second intro drop-off, Shorts
  Viewed vs Swiped Away, traffic sources, and outlier multiples to decide what
  to stop, fix, or double down on. Use when the user pastes Studio metrics and
  asks "why did my video flop", "read my YouTube analytics", or "audit my channel
  performance".
---

# yt-audit

Generic YouTube rules are only guesses until tested against **your own YouTube
Studio history**. Your last 20-30 uploads tell the real story.

## Input

Ask for whichever Studio numbers or screenshots the user has:
- Per-video: title, format (Long vs Short), runtime, **Impressions**, **CTR%**,
  **Average View Duration (AVD)** / **Average Percentage Viewed (APV%)**,
  **Views**, **Subscribers gained**, and primary **Traffic Source** (Browse,
  Suggested, Search, Shorts Feed).
- Even better: screenshots of the **Key Moments for Audience Retention** chart
  (especially the **First 30 Seconds Intro %**), or for Shorts the **Viewed vs
  Swiped Away %** breakdown.

Also read `~/.gemini/config/youtube/voice.md` or `~/.claude/youtube/voice.md`
(whichever exists) and `log.md` (`~/.gemini/config/youtube/log.md` or
`~/.claude/youtube/log.md`) if present to match past title/hook formulas and
business goals. Never log into Studio on the user's behalf.

## Step 1: compute the numbers that tell the truth

Raw views confuse creators because Search vs Browse vs Shorts follow different
curves. Calculate and inspect:

| metric | how to read it |
| --- | --- |
| **Outlier multiple** | `views / channel median views` — isolates real breakouts from baseline subscribers |
| **30s Intro Hold** | `% still watching at 0:30` (long-form) — tests Title + Thumbnail + Opening alignment |
| **Shorts Viewed %** | `Viewed vs Swiped Away` — target `>= 70-75%` Viewed for meaningful feed expansion |
| **Subs per 1,000 views** | `(subscribers_gained / views) * 1000` — measures channel-topic fit |
| **Traffic Source split** | Search grows slowly for years; Browse/Suggested spikes fast and grades CTR + Watch Time Share strictly |

## Step 2: the CTR vs AVD 2x2 diagnosis (Long-form)

Never give generic advice before placing each video in the 2x2 matrix:

| CTR (Packaging) | AVD / Retention (Video) | Diagnosis & exact next move |
| --- | --- | --- |
| **LOW** | **HIGH** | **Packaging problem, NOT a video problem.** People who clicked loved it, so the title/thumbnail failed Browse/Suggested. Re-run `/yt-title` + `/yt-thumb` (`Test & Compare`) on this video! |
| **HIGH** | **LOW** (esp. sharp 0:00-0:30 drop) | **Clickbait / Intro mismatch.** Packaging earned the click, then the first 30s disappointed or wandered. Fix intro alignment and pacing with `/yt-script` (`beats.py --mode long`). |
| **LOW** | **LOW** | **Weak premise or wrong viewer fit.** Stop making this topic/angle; collect fresh niche outliers with `/yt-viral`. |
| **HIGH** | **HIGH** | **Breakout formula.** Build a sequel, carve Shorts feeders (`/yt-repurpose`), and feature it on the homepage (`/yt-channel`). |

## Step 3: separate honest evidence from small-sample noise

- Always compare the **top 5 outliers** against the **bottom 5** side by side.
- State the sample size plainly (`n=24 uploads` vs `n=6 uploads`). Never invent
  universal rules off 4 videos.
- Check publish hour **last** — 95% of flops are packaging, 0:30 drop-off, or
  topic mismatch, not Tuesday vs Thursday.

## Output

```
YOUTUBE AUDIT  ·  22 uploads (14 Long, 8 Shorts)  ·  long median: 2,800 views

TOP OUTLIERS
  11.4x  31,900 views  CTR 8.6%  AVD 54% (0:30 hold 74%)  #15 I Replaced X With Y  [Browse]
   5.8x  16,200 views  CTR 7.1%  AVD 49% (0:30 hold 68%)  #5  Built Without Y        [Suggested]

FIX IMMEDIATELY (Low CTR + High AVD -> Packaging Swap)
  1.1x   3,100 views   CTR 2.3%  AVD 61%  "Workflow Tutorial Ep. 4" -> swap Title + Thumb via /yt-title

UNDERPERFORMERS
  0.3x     840 views   CTR 6.9%  AVD 22% (0:30 hold 39%)  -> sharp intro drop; greetings wasted 0:25

SHORTS CHECK
  Avg Viewed%: 61% (needs 70%+). Hooks with greetings lost at 0:02; cost/demo hooks hit 76%.

VERDICT
  STOP:       "Ep. #" titles and 20-second talking intros.
  FIX TODAY:  Run Test & Compare thumbnails + new titles on the 2 high-AVD / low-CTR uploads.
  DOUBLE DOWN: Cost-comparison replacement tests (#15) and Built-Without (#5) premises.
```

Hand conclusions directly into `/yt-plan` and `/yt-viral`.
