---
name: yt-title
description: >-
  Write and score YouTube video titles from 24 proven formulas - fits before
  mobile truncation, frontloads stakes in the first 40 characters, pairs with a
  thumbnail angle, and strips clickbait clutter. Use whenever the user says
  "write a YouTube title", "title options", "score my title", "fix my CTR", or
  is packaging a video before filming.
---

# yt-title

On YouTube, packaging comes **before** the script. A great video with a weak
title dies at 200 Browse impressions.

One tool lives in this folder and it runs locally:

```bash
python3 titlescore.py titles.txt
python3 titlescore.py --title "I Replaced Photoshop With Photopea for 30 Days"
python3 titlescore.py titles.txt --json
```

## Before you write

1. Read `~/.gemini/config/youtube/voice.md` or `~/.claude/youtube/voice.md`
   (whichever exists). Check what the user calls things, what numbers or proof
   they actually own, and what topics are off limits. If neither exists, ask
   for three recent titles or transcripts and draft `voice.md` first.
2. Read `titles.json` in this folder (24 formulas, each carrying `template`,
   `example`, `thumb_angle`, `best_for`, `trap`, and `match`).
3. If `~/.gemini/config/youtube/swipe.md` or `~/.claude/youtube/swipe.md`
   exists, read it. Those are the outlier title formulas outperforming right now
   in the user's own niche.
4. Confirm the **single target viewer and payoff** before writing. If the user
   only gave a broad topic ("AI coding"), ask one batched question: what did you
   build/test, what did it cost or save, and who specifically needs it?

## The rules that move Browse & Suggested CTR

- **40 to 60 characters is the sweet spot.** YouTube caps titles at 100
  characters, yet Browse Home, Suggested sidebars, and mobile truncate around
  ~65 characters. Anything after character 65 is invisible when a stranger
  decides whether to click.
- **Frontload the tension inside the first 40 characters.** Do not spend the
  front of your title on `Ep. 12 |`, `Part 2:`, `Vlog #8 -`, or `In Today's
  Video`.
- **Never repeat the thumbnail text.** Title + Thumbnail are two halves of one
  thought. Title supplies the cognitive question or constraint; Thumbnail supplies
  the visual proof or shock (see `yt-thumb`).
- **Numbers, currencies, and proper nouns beat adjectives.** `$1,400`, `Rp 5 jt`,
  `30 Days`, and `Photopea` beat `amazing`, `best`, and `insane`.
- **Zero `#hashtags` and zero ALL CAPS shouting** (`MUST WATCH`, `GONE WRONG`).
- **Never invent metrics.** If proof is missing, leave `{{your number}}` and
  flag it.

## The workflow

1. Pick **5 distinct formulas** from `titles.json` that honestly fit the video
   (different angles: e.g., Cost/Time Reveal, Contrarian Mistake, How I Built X
   Without Y, Extreme Experiment, Hidden Reason).
2. Write one crisp candidate title per formula, plus the matching `thumb_angle`
   note so title and thumbnail never duplicate each other.
3. Score all 5 with `titlescore.py`:
   ```bash
   python3 titlescore.py candidates.txt
   ```
   Discard anything below 65 or carrying a dealbreaker. Fix the weakest property
   named by the scorer and re-run.
4. Run the winning titles through `/yt-human` so no AI hype words sneak in.
5. Hand the top 2-3 titles straight to `/yt-thumb` to design 3 distinct Test &
   Compare thumbnails before writing a single word of the script.
6. Print the receipt:

```
TITLES READY  (packaging lock before scripting)
  89.4 STRONG  #15 I Replaced X With Y    "I Replaced Photoshop With Photopea for 30 Days" (47 chars)
               thumb: Old logo in trash, Photopea icon glowing; "$0 vs $22/MO"
  84.2 STRONG  #5  Built Without Y        "How I Edit 4K Thumbnails Without Paying Adobe" (45 chars)
               thumb: Clean layered PSD export + crossed-out Creative Cloud badge; "FREE TOOL"
  78.8 STRONG  #1  Cost / Time Reveal     "I Cancelled $264/Yr of Software for This Free Tool" (50 chars)
               thumb: Cancelled billing invoice + checkmark; "SAVED $264"

Next: run /yt-thumb for Test & Compare concepts, or reply "yes" to log.
```

Never auto-post or edit YouTube Studio directly. On "yes", append the chosen
title, formula id, and date to `~/.gemini/config/youtube/log.md` (or
`~/.claude/youtube/log.md`).
