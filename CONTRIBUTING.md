# Contributing to youtube-agent-skill

Contributions that keep this pack accurate, honest, and genuinely useful across English and Bahasa Indonesia are welcome.

## What helps most

- Add proven YouTube title formulas in `skills/yt-title/titles.json` or Shorts hook formulas in `skills/yt-short/hooks.json` with tested regexes.
- Add YouTube boilerplate or Indonesian AI slop phrases in `skills/yt-human/slop.json`.
- Improve chapter/description validation in `skills/yt-desc/description.py` or channel scoring in `skills/yt-channel/rubric.json`.
- Keep platform limits grounded in current platform behavior. If a character limit or policy changed, cite the official source in your PR.
- Keep all CLI tools zero-dependency Python 3 standard library only, with UTF-8 stdout/stderr guards for Windows compatibility.
- Keep zero fabricated examples or engagement guarantees.

## Workflow

1. Fork this repository and create a topic branch from `main`.
2. Edit the skill markdown, JSON data, or Python script.
3. Run the automated verification suite locally before committing:

```bash
python -m compileall -q skills tests
python -m unittest discover -s tests -v
```

On Windows PowerShell:

```powershell
py -3 -m compileall -q skills tests
py -3 -m unittest discover -s tests -v
```

4. Open a pull request explaining what changed and what real test or platform change motivated it.

## License

By contributing, you agree that your contributions will be licensed under the repository's [MIT License](LICENSE).
