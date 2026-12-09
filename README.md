# The YouTube agent skill

Thirteen agent skills that run a YouTube channel, packaging-first. Free, MIT,
zero signup, zero API keys, and zero external Python dependencies.

On YouTube, a good script buried under weak packaging never gets tested by the
audience. So this pack works in platform order: score candidate titles off 24
formulas before filming, pair the winner with 3 genuinely distinct Test &
Compare thumbnail briefs, time your 30-second intro and 60-90s re-hooks (or
3-second Shorts hooks), lint the description and `0:00` chapters, strip AI and
YouTube boilerplate before recording, and audit Studio metrics by CTR vs AVD.

**Nothing gets uploaded or posted automatically.** These skills research,
score, lint, and draft. You film and publish.

## Install

### Antigravity

Clone and link or copy into your Antigravity plugins or skills directory:

```bash
git clone https://github.com/alkhayaadity/youtube-agent-skill.git
# As an Antigravity plugin (macOS/Linux):
cp -r youtube-agent-skill ~/.gemini/config/plugins/youtube-agent
# Or copy individual skill folders:
cp -r youtube-agent-skill/skills/yt-* ~/.gemini/config/skills/
```

On Windows PowerShell:

```powershell
git clone https://github.com/alkhayaadity/youtube-agent-skill.git
Copy-Item -Recurse youtube-agent-skill $env:USERPROFILE\.gemini\config\plugins\youtube-agent
```

### Claude Code

```bash
git clone https://github.com/alkhayaadity/youtube-agent-skill.git
cp -r youtube-agent-skill/skills/yt-* ~/.claude/skills/
```

Or via marketplace:

```
/plugin marketplace add alkhayaadity/youtube-agent-skill
/plugin install youtube-agent
```

### Set up `voice.md` first

Copy `templates/voice.md` to `~/.gemini/config/youtube/voice.md` (or
`~/.claude/youtube/voice.md`) and fill it in, or paste three of your own video
transcripts and ask the agent to write `voice.md` from them. Every skill in the
pack reads it so scripts match your spoken cadence and never invent proof.

## The thirteen skills

| command | what it does |
| --- | --- |
| `/yt-title` | 24 YouTube title formulas in [titles.json](skills/yt-title/titles.json) + 5-property title scorer (`titlescore.py`) before designing thumbnails. |
| `/yt-thumb` | Thumbnail briefs paired to the title: <=4 words, zero title repetition, <=3 visual focal elements, 36px mobile check, and 3-variant `Test & Compare` hypotheses. |
| `/yt-script` | Long-form (`--mode long`, 150 wpm, 30s intro + 60-90s re-hooks) and Shorts (`--mode short`, 165 wpm, 3s hook + 4s beats + loop) timed via `beats.py`. |
| `/yt-short` | 26 YouTube Shorts hook formulas ([hooks.json](skills/yt-short/hooks.json)) + 5-property `Viewed vs Swiped Away` hook scorer (`hookscore.py`) + Related Video bridge. |
| `/yt-desc` | Description linter (`description.py`): 5,000-char cap, ~150-char above-the-fold preview box, clickable link check, `0:00+` chapter validator, search terms, <=3 hashtags. |
| `/yt-viral` | Ranks competitor long-form videos or Shorts by outlier multiple over channel median/subscribers (`swipe.py`) and writes `swipe.md`. |
| `/yt-channel` | Scores your channel page out of 100 against a [12-part rubric](skills/yt-channel/rubric.json) (2560x1440 banner safe zone, trailer vs spotlight, shelves, last-9 thumbnails, Shorts bridge) and rewrites fix-first. |
| `/yt-community` | Community Tab workflows: topic-validation polls, image polls, quizzes, behind-the-scenes teasers, and catalog resurfaces. |
| `/yt-plan` | Packaging-first weekly/monthly calendar combining Long-form anchors, Shorts feeders, and pre-shoot Community polls. |
| `/yt-human` | Strips invisible characters, typographic tells, stock AI words, and YouTube boilerplate (`humanize.py`), then scores 5 human-voice checks (`detect.py`). |
| `/yt-reply` | 4 Pinned Comment converter templates + 6-bucket comment triage flagging recurring questions for Comment-to-Short replies. |
| `/yt-repurpose` | Two-way extraction: Long video -> 4-6 standalone Shorts + 2 Community posts, or podcast/blog -> packaged Long video + beat outline. |
| `/yt-audit` | YouTube Studio post-mortem: Browse/Suggested CTR vs AVD 2x2 diagnosis, 0:30 intro drop-off, Shorts `Viewed vs Swiped Away`, outlier multiple. |

## The seven local Python tools

Pure Python 3 stdlib, zero external dependencies, zero network calls, Windows UTF-8
safe (`py -3` on Windows, `python3` on macOS/Linux), English and Indonesian
markers supported, and `--json` available on every tool.

### 1. Titles (`titlescore.py`)

```bash
python3 skills/yt-title/titlescore.py candidates.txt
python3 skills/yt-title/titlescore.py --title "Rugi Rp 5 Juta Gara-Gara Salah Pilih Kamera Pemula"
```

Real output from running `titlescore.py`:

```
TITLE RANKING
==============================================================================
->  85.4 STRONG  I Replaced Photoshop With Photopea for 30 Days
        formula: #15 I Replaced X With Y | weakest: STAKES (72)
    82.2 STRONG  Stop Optimizing Upload Times (Fix These 30 Seconds)
        formula: #6 Contrarian Mistake | weakest: STAKES (72)
    34.3 WEAK    How to Edit Audio Faster
        formula: #21 Direct Search Utility (How-To) | weakest: SPECIFICITY (15)
     0.0 WEAK    Ep. 12 | MY MORNING ROUTINE #productivity MUST WATCH
        formula: custom | weakest: CLARITY (0)
        dealbreaker: ALL CAPS shouting (3+ consecutive caps words). Triggers clickbait fatigue on Browse.
        dealbreaker: Hashtag in the title. YouTube displays up to 3 hashtags from the description above the title; keep them out of the title.
        dealbreaker: Leading episode/part prefix ('Ep. 12 |', 'Part 1:'). Strangers skip titles that feel mid-series.
        dealbreaker: Empty hype phrase ('MUST WATCH', 'SHOCKING', 'GONE WRONG'). State the real stake or result instead.

Pair the top 2-3 with distinct thumbnail concepts and test.
```

```
TITLE SCORE
==================================================================
  "Rugi Rp 5 Juta Gara-Gara Salah Pilih Kamera Pemula"
  Formula: #1 Cost / Time Reveal

  LENGTH        ######################## 100.0
                50 / 100 chars (ideal 40-60 before ~65-char mobile/Browse cut)
  SPECIFICITY   ######################## 100.0
                4 concrete marker(s): Rp 5 Juta, rugi, rp
  STAKES        ######################## 100.0
                3 tension/curiosity marker(s): rugi, salah, price/cost
  FRONTLOAD     ######################## 100.0
                hook lands at char 1 (inside first 40 chars)
  CLARITY       ######################## 100.0
                clean, scannable packaging
------------------------------------------------------------------
  TITLE SCORE   ######################## 100.0   STRONG
```

### 2. Shorts Hooks (`hookscore.py`)

```bash
python3 skills/yt-short/hookscore.py hooks.txt
```

Real output from running `hookscore.py`:

```
SHORTS HOOK RANKING
==============================================================================
-> 100.0 STRONG  Nobody tells you that 65% Viewed on Shorts still dies.
        weakest: LENGTH (100)
    81.4 STRONG  I lost $18,000 because one contract clause was missing.
        weakest: ADDRESS (70)
    10.0 WEAK    Hey guys welcome back! Subscribe for part 2 of my setup!
        weakest: FRONTLOAD (10)
        dealbreaker: Shorts dealbreaker ('subscribe for part 2' / 'like and subscribe') inside the hook destroys Viewed%.
        dealbreaker: Greeting opener. Shorts viewers swipe away during greetings.

Shoot the top one. If the top one is under 50, rewrite the hook before filming.
```

```
SHORTS HOOK RANKING
==============================================================================
->  93.8 STRONG  Jangan buang Rp 500rb buat mic sebelum kamu cek settingan ini.
        weakest: LENGTH (88)
    84.4 STRONG  Aku rugi Rp 12 juta karena salah pilih hosting lokal.
        weakest: ADDRESS (70)
     0.0 WEAK    Halo guys di video kali ini aku mau bahas kamera baru.
        weakest: FRONTLOAD (0)
        dealbreaker: Video preamble. Cut the setup and start on the payoff.
        dealbreaker: Greeting opener. Shorts viewers swipe away during greetings.

Shoot the top one. If the top one is under 50, rewrite the hook before filming.
```

### 3. Long-Form & Shorts Beat Sheets (`beats.py`)

```bash
python3 skills/yt-script/beats.py script.txt --mode long --target 120
python3 skills/yt-script/beats.py short.txt --mode short --target 25
```

Real output from running `beats.py` in `--mode long` and `--mode short`:

```
BEAT SHEET (LONG)  ·  284 words  ·  ~1:53.6 (113.6s) at 150 wpm  ·  target 120s
===============================================================================
  0:00.0   6.8s  INTRO   I spent $1,400 testing six budget studio mics over 14 days so you don't...
  0:06.8   6.8s  INTRO   Here is the exact audio flaw that ruined three of my client interviews ...
  0:13.6   6.8s  INTRO   Wait until you hear the $49 USB mic compared side by side with the $400...
  0:20.4   6.0s  INTRO   Most creators blame their room echo, when the real culprit is gain stag...
  0:26.4   7.6s  INTRO   When you plug a dynamic capsule straight into a cheap laptop preamp, th...
...
  1:00.0   4.4s  REHOOK  [RE-HOOK] Now here's the catch nobody mentions about expensive XLR inte...
...
  1:32.0   6.4s  REHOOK  [RE-HOOK] Why did the $400 mic lose a blind test? Look at the polar rej...
  1:38.4   6.8s          A cardioid dynamic mic drops rear room noise by nearly 15 decibels comp...
  1:45.2   8.4s  END/CTA If you want the exact OBS filter chain I used on that $49 test, watch t...
-------------------------------------------------------------------------------
  - 30s intro check PASS: 7 concrete marker(s) and a clear payoff promise inside 0:00-0:30.
  - Re-hook cadence PASS: 2 pattern interrupt(s), averaging every 28s (target 60-90s).
  - Length is on target (113.6s vs 120.0s).
```

```
BEAT SHEET (SHORT)  ·  40 words  ·  ~0:14.6 (14.6s) at 165 wpm  ·  target 25s
=============================================================================
  0:00.0   3.3s  HOOK    Nobody tells you 65% Viewed on Shorts still dies.
                         ^ hook runs 3.3s, past 3s
  0:03.3   2.9s          Look at the retention dip in second two.
  0:06.2   2.9s  MID     I cut my 4-second greeting down to zero.
  0:09.1   2.5s          Viewed jumped from 65% to 81% overnight.
  0:11.6   2.9s  CTA     Stop explaining and start with the 65% number.
-----------------------------------------------------------------------------
  - Beat 1 takes 3.3s. Cut it to 8 words or fewer or viewers swipe away before the hook lands.
  - Loops: final beat echoes "65%" from beat 1 for higher replay rate.
  - 10.5s under target. Add ~28 words or shoot tight.
```

### 4. Description & Chapter Linter (`description.py`)

```bash
python3 skills/yt-desc/description.py desc.txt --keywords "youtube audio,blind wav"
```

Real output from running `description.py`:

```
DESCRIPTION LINT  ·  452 / 5000 chars  ·  4 chapters  ·  3 hashtags
===================================================================

  WHAT VIEWERS SEE BEFORE "...more"
  +--------------------------------------------------------+
  | I tested 6 mics over 14 days for YouTube audio.        |
  | Download the blind WAV test pack:                      |
  | https://example.com/mic-test                           |
  |                                                        |
  | Here is the full breakdown comparing $                 |
  +----------------------------------------------- ...more +

  PASS  LENGTH            452 / 5000 characters
  PASS  ABOVE THE FOLD    first line (47 chars) fits cleanly inside the 150-char fold
  PASS  CLICKABLE LINK    1 clickable link(s) inside the 150-char above-the-fold preview
  PASS  CHAPTERS          4 valid chapters starting at 0:00 (strictly ascending, all >=10s)
  PASS  HASHTAGS          3 / 3 max displayed tags: #youtubeaudio #homestudio #creatorgear
  PASS  PRIMARY CTA       single clear CTA: get resource / click link
  PASS  SEARCH TERMS      2/2 present, 2 inside first 150 chars
-------------------------------------------------------------------
  VERDICT  READY
```

And when chapters violate YouTube's rules or a draft carries Instagram carry-over
slop:

```
  FAIL  CLICKABLE LINK    says 'link in bio' - YouTube descriptions support clickable https:// links directly
  FAIL  CHAPTERS          first timestamp is 0:20, must start at 00:00 or 0:00; only 2 chapter(s), YouTube requires at least 3; chapter 'Pembukaan yang salah karena tidak mulai dari 0:00' (0:20 -> 0:25) is 5s, minimum is 10s
  FAIL  HASHTAGS          6 hashtags - YouTube displays only the first 3 above the title; cut the rest
  VERDICT  FIX
```

### 5. Humanizer & Detection Panel (`humanize.py`, `detect.py`)

```bash
python3 skills/yt-human/humanize.py draft.txt -o clean.txt --report
python3 skills/yt-human/detect.py draft.txt clean.txt
```

Real output from running `humanize.py` and `detect.py`:

```
AI DETECTION PANEL  -  slop_en.txt
==============================================================
  BURSTINESS    ##################......  76.3
                variation 0.59 across 6 sentences (want 0.55+)
  SPECIFICITY   ######################## 100.0
                6 concrete markers, 7.7 per 100 words (want 4+)
  SLOP DENSITY  ........................   0.0
                17 stock terms, 21.8 per 100 words (before we get started, crucial, drop a comment down below, elevate, ...)
  FINGERPRINT   ........................   0.0
                1 invisible, 1 em dash, 0 curly quote, 0 ellipsis, 1 hard space
  VOICE         #################.......  70.0
                3.8 contractions/spoken markers, 10.3 personal pronouns per 100 words, 6 structural tell(s) [yt-greeting, yt-preamble, yt-sub-beg]
--------------------------------------------------------------
  HUMAN SCORE   #######.................  29.6   FLAGGED

  Weakest signal: SLOP DENSITY. Fix that first.


AI DETECTION PANEL  -  clean_en.txt
==============================================================
  BURSTINESS    #################.......  69.3
                variation 0.55 across 4 sentences (want 0.55+)
  SPECIFICITY   ######################## 100.0
                5 concrete markers, 11.4 per 100 words (want 4+)
  SLOP DENSITY  ######################## 100.0
                0 stock terms, 0.0 per 100 words
  FINGERPRINT   ######################## 100.0
                0 invisible, 0 em dash, 0 curly quote, 0 ellipsis, 0 hard space
  VOICE         ######################..  91.5
                2.3 contractions/spoken markers, 13.6 personal pronouns per 100 words, 0 structural tell(s)
--------------------------------------------------------------
  HUMAN SCORE   ####################....  83.0   PASS

  29.6 FLAGGED  ->  83.0 PASS   (+53.4)
```

### 6. Competitor Outlier Swipe File (`swipe.py`)

```bash
python3 skills/yt-viral/swipe.py captured.tsv --out ~/.gemini/config/youtube/swipe.md
python3 skills/yt-viral/swipe.py shorts.tsv --hooks skills/yt-short/hooks.json
```

Real output from running `swipe.py`:

```
SWIPE FILE (long-form)  ·  5 uploads  ·  5 channels  ·  baseline: channel median
================================================================================
    45.0x  title  85  #15 I Replaced X With Y      @solobuilder        189,000
           "I Replaced Photoshop With Photopea for 30 Days"
    15.0x  title  85  #3  I Tried X So You Don't H @creatorlab          76,500
           "I Tested 11 AI Note Apps So You Don't Have To"
    14.5x  title 100  #1  Cost / Time Reveal       @indiedevid          94,000
           "Rugi Rp 5 Juta Gara-Gara Salah Pilih Kamera Pemula"
     0.9x  title  50  -   unclassified             @technews            95,000
           "Weekly Tech Recap Episode 42"
     0.6x  title  37  -   unclassified             @slowvlogs           52,000
           "My Quiet Morning Desk Routine in May"
--------------------------------------------------------------------------------
WHAT IS OUTPERFORMING IN THIS BATCH
  top third by outlier:  I Replaced X With Y x1
  median title score:   top 85  vs bottom 37
  median word length:    top 8 words  vs bottom 7 words
  unclassified:          2 of 5. Review those manually for new patterns.
```

## Honest fine print

- **No auto-upload, no Studio login, no scraping.** Every skill outputs
  copy-ready files and checklists. You run YouTube Studio and your camera.
- **Scorers are local heuristics, not view predictors.** `titlescore.py` and
  `hookscore.py` exist to catch weak, vague, truncated, or boilerplate-heavy
  lines before filming. Actual CTR and `Viewed vs Swiped Away` depend on your
  thumbnail, delivery, audio, and niche audience — always trust YouTube Studio
  retention charts over any text heuristic.
- **`detect.py` runs five local checks offline.** It is not GPTZero,
  Originality, Turnitin, or Copyleaks and makes zero claim of "undetectability".
- **Zero fabricated proof.** When a draft needs real numbers, budgets, or
  timestamps you have not supplied, the skills insert `{{your number}}` and flag
  it rather than inventing fake results.
- **Platform specs change.** Chapter rules, Shorts max length (up to 3 minutes),
  and Test & Compare behavior reflect current YouTube mechanics; if YouTube
  updates a UI limit, treat YouTube Studio documentation as ground truth.

## Files

```
skills/yt-title/titles.json        24 YouTube title formulas + thumb angles + regex
skills/yt-title/titlescore.py      5-property YouTube title scorer & ranker
skills/yt-thumb/SKILL.md           thumbnail design rules + Test & Compare brief
skills/yt-script/beats.py          long-form (150 wpm) & Shorts (165 wpm) beat timer
skills/yt-short/hooks.json         26 Shorts hook formulas + on-screen cards + regex
skills/yt-short/hookscore.py       5-property Shorts Viewed vs Swiped Away scorer
skills/yt-desc/description.py      5,000-char, 150-char fold, link & 0:00 chapter linter
skills/yt-viral/swipe.py           outlier ranker & formula classifier (long & Shorts)
skills/yt-channel/rubric.json      100-point 12-part channel audit rubric
skills/yt-community/SKILL.md       Community Tab validation polls, quizzes & teasers
skills/yt-plan/SKILL.md            packaging-first weekly & monthly flywheel planner
skills/yt-human/slop.json          18 invisible, 11 typographic, core + YouTube EN/ID slop
skills/yt-human/humanize.py        3-pass text cleaner + structural tell reporter
skills/yt-human/detect.py          5-check offline EN + ID human-voice panel
skills/yt-reply/SKILL.md           Pinned Comment converters & comment triage
skills/yt-repurpose/SKILL.md       two-way Long <-> Shorts & external asset repurposing
skills/yt-audit/SKILL.md           YouTube Studio CTR vs AVD 2x2 post-mortem
templates/voice.md                 channel voice & proof template
templates/voice-id.md                  Bahasa Indonesia creator voice profile template
tests/test_tools.py                    Automated unittest & CLI test suite
.github/workflows/ci.yml               GitHub Actions CI (Python 3.10 & 3.12)
CONTRIBUTING.md                        Contribution guide for formulas, slop, and tests
```

## What Alkhaya Added

13 YouTube-native skills (`yt-title`, `yt-thumb`, `yt-script`, `yt-short`, `yt-desc`, `yt-viral`, `yt-channel`, `yt-community`, `yt-plan`, `yt-human`, `yt-reply`, `yt-repurpose`, `yt-audit`), 24 title formulas + 26 Shorts hook formulas, dual-mode `beats.py` (`--mode long` 150 wpm & `--mode short` 165 wpm), `0:00` chapter & 150-char description linter, 100-point channel rubric, bilingual English + Bahasa Indonesia (`EN + ID`) scoring & humanizer support, Windows UTF-8 safe stdlib Python, Antigravity plugin manifest (`plugin.json`), automated `unittest` suite, and GitHub Actions CI.

## Attribution & Alkhaya Social Agent Skill Suite

- **Attribution (MIT License):** Architecture, verification honesty, 3-pass humanizer / 5-check detection structure, and the base English slop lexicon are derived from Jake Schincariol's [`instagram-agent-skill`](https://github.com/Jakeschincariol/instagram-agent-skill) (`Copyright (c) 2026 Jake Schincariol`, MIT License).
- **Maintainer:** Built and maintained by **Alkhaya** ([github.com/alkhayaadity](https://github.com/alkhayaadity) | [lynk.id/al_zy](https://lynk.id/al_zy) | IG `@adityalkhaya` | TikTok `@zerovibecode` | YouTube `@mulaicodedari0`).
- **Companion Repositories:**
  - [`tiktok-agent-skill`](https://github.com/alkhayaadity/tiktok-agent-skill) (13 TikTok skills, `tt-*`)
  - [`youtube-agent-skill`](https://github.com/alkhayaadity/youtube-agent-skill) (13 YouTube skills, `yt-*`)
  - [`facebook-agent-skill`](https://github.com/alkhayaadity/facebook-agent-skill) (13 Facebook skills, `fb-*`)
  - [`threads-agent-skill`](https://github.com/alkhayaadity/threads-agent-skill) (12 Meta Threads skills, `th-*`)
  - [`instagram-agent-skill` (fork)](https://github.com/alkhayaadity/instagram-agent-skill) (upstream by Jake Schincariol)
  - [`Bahasabening`](https://github.com/alkhayaadity/Bahasabening) (open-source Indonesian prompt & token compressor)

## License

Dual-copyright MIT License: `Copyright (c) 2026 Alkhaya` and `Portions derived from instagram-agent-skill, Copyright (c) 2026 Jake Schincariol`. See [LICENSE](LICENSE).
