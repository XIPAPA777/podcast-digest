# Podcast Digest - 小宇宙播客智能速览

A Claude Code skill that automatically summarizes [小宇宙](https://xiaoyuzhoufm.com) podcast episodes into structured digests.

## Features

- Topic outline with timestamps
- Golden quotes extraction
- Highlight segment recommendations
- One-line takeaway
- Self-contained HTML + PDF output

## Usage

Provide a 小宇宙 episode URL:

```
帮我总结这期播客 https://www.xiaoyuzhoufm.com/episode/xxxxx
```

Trigger verbs: `总结播客` / `播客摘要` / `播客笔记` / `podcast digest` / `/podcast-digest`

## Installation

Copy all files to `~/.claude/skills/podcast-digest/`:

```bash
mkdir -p ~/.claude/skills/podcast-digest
cp SKILL.md extract_xiaoyuzhou.py podcast-template.html html_to_pdf.js ~/.claude/skills/podcast-digest/
```

## Files

| File | Description |
|------|-------------|
| `SKILL.md` | Core skill instructions |
| `extract_xiaoyuzhou.py` | Episode data extraction (stdlib only) |
| `podcast-template.html` | HTML template with styling |
| `html_to_pdf.js` | Puppeteer PDF fallback script |

## License

MIT
