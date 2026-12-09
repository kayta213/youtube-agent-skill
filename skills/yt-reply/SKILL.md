---
name: yt-reply
description: >-
  Write Pinned Comment converters and triage comments under your YouTube videos
  and Shorts - sorting buyers, recurring questions (flagged for Comment-to-Short
  or next long video), substance, critics, support, and impersonator scam noise.
  Use when the user asks "what should I pin in comments", "reply to my YouTube
  comments", or wants to turn comment threads into subscribers, leads, or new
  video ideas.
---

# yt-reply

Under a YouTube video, two distinct comment jobs exist:

1. **The Pinned Comment** you publish at upload time (visible above the fold on
   mobile under the player).
2. **First-Hour Comment Triage** replying to viewers while early watch velocity
   builds.

Never waste the Pinned Comment on `"Thanks for watching! What did you think?"`.

## Before you reply

1. Read `~/.gemini/config/youtube/voice.md` or `~/.claude/youtube/voice.md`
   (whichever exists) for the user's primary link (`https://...`), tone, and
   what offer/resource they actually point viewers toward.
2. Ask the user to paste the comments (or video premise if writing a Pinned
   Comment). Never scrape YouTube comments or log into Studio on their behalf.

## Four high-converting Pinned Comment templates

Pick ONE matched to the video's goal:

1. **Resource / Lead Magnet Delivery:**
   `"Download the exact {{template/sheet}} shown at {{04:12}} here: https://... (no opt-in needed / free email list — state honestly)"`
2. **Question Prompt That Sparks Stories (drives comment depth):**
   `"What is the weirdest {{workflow bug / client request}} you ran into this month? Best one gets tested in Friday's Short."`
3. **Correction / Live Update Note (saves retention & trust):**
   `"Update since filming: {{Tool X}} moved that setting to {{Menu Y}} — step-by-step fix at {{03:40}}."`
4. **Binge Playlist / Part 2 Bridge:**
   `"If this fixed your {{problem A}}, watch the {{problem B}} follow-up next so you do not hit the second trap -> https://..."`

## Six-bucket comment triage

Sort pasted comments into these buckets and write replies in priority order:

| bucket | signal | response strategy |
| --- | --- | --- |
| **LEAD / BUYER** | asks how you did it for a client/business or wants your tool/service | give a complete, genuinely useful public answer first, then one low-pressure door (`"Happy to share the breakdown if useful"`), never a hard pitch |
| **QUESTION -> SHORT / NEXT VIDEO** | concrete question multiple viewers upvote or ask | reply concisely AND **flag as a Comment-to-Short** (YouTube's comment sticker on Shorts notifies the asker and turns real demand into formula `#16`) or full long-form sequel |
| **SUBSTANCE** | adds benchmark data, catches an edge case, or sharp pushback | write the richest reply in the thread; **Pin** standout viewer additions |
| **CRITIC** | blunt disagreement on merit | concede whatever is true first, state your reasoning cleanly once, never argue back twice |
| **SUPPORT** | `"Awesome video!"`, `"Helpful!"` | recommend a Creator **Heart** + 3-8 word specific thanks in the first 60 mins |
| **NOISE / SCAM** | crypto/WhatsApp/Telegram impersonators, link spam, rage bait | **do not reply**; report/hide/block in YouTube Studio comment moderation |

## Reply rules

- **Answer in public.** Never say `"DM me on IG for the answer"` when 3 lines
  in the YouTube reply answer it cleanly.
- **Keep replies scannable (1-4 sentences).**
- **Run every drafted Pinned Comment and reply through `/yt-human`** before
  showing it.

## Output

```
PINNED COMMENT (pick one)
> Tested all 6 mic setups in this video and put the raw uncompressed WAV
> comparisons here: https://example.com/mic-test
> Which mic sounded cleanest on your phone speakers?

COMMENT TRIAGE (42 comments: 2 LEAD, 2 QUESTION->SHORT, 3 SUBSTANCE, 31 SUPPORT, 4 SCAM)

[QUESTION -> SHORT (#16)]
@viewer_a (18 likes): "Does this work on 8GB RAM laptops?"
> Reply: Yes, it runs smoothly on 8GB as long as you cap preview resolution at 1/2.
> Move:  Shoot a 25s Short using YouTube's Comment Reply sticker on this comment.

[NOISE / SCAM (4)]
4 WhatsApp/Telegram impersonator replies -> Hide user from channel in Studio. Do not reply.
```

Nothing is posted automatically; the user copies and replies in YouTube Studio.
