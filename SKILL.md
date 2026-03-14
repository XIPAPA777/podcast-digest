---
name: podcast-digest
description: "Summarize xiaoyuzhoufm.com (小宇宙) podcast episodes into structured digests with topic outlines, golden quotes, and highlight timestamps. Outputs self-contained HTML and PDF. Use when the user provides a xiaoyuzhoufm.com episode URL and wants to summarize, digest, or take notes on a podcast episode. Trigger verbs: 总结播客, 播客摘要, 播客笔记, podcast digest, summarize podcast, 播客总结, 听后笔记, 小宇宙总结, /podcast-digest."
license: MIT
---

# Podcast Digest - 小宇宙播客智能速览

## Silent Execution Protocol

**CRITICAL — Follow this throughout the entire execution.**

- Do NOT ask for confirmation to proceed at any step.
- Do NOT ask "should I continue?", "do you want me to...", or "need more info?".
- Generate the full output in one go, from data extraction to final HTML/PDF.
- If data is missing, use defaults from the Error Handling section.
- If a step fails, log the error silently and continue with degraded output.
- Do NOT pause between steps to show intermediate results.
- Complete ALL steps (extract → analyze → summarize → HTML → PDF) in a single uninterrupted execution.
- The only acceptable output to the user is the final HTML and PDF files.

## Overview

**Input**: A xiaoyuzhoufm.com episode URL (required) + optional transcript text pasted by user
**Output**: Self-contained HTML file + PDF file — structured podcast digest in Chinese

## Workflow

### Step 1: Parse Input

Identify components from user message:

1. **URL** (required): Extract URL matching `xiaoyuzhoufm.com/episode/{eid}`
2. **Transcript** (optional): Any large block of Chinese text provided alongside the URL

If URL points to `/podcast/` instead of `/episode/`, inform user once: "请提供具体节目链接（/episode/...）而非播客主页链接" — then STOP.

### Step 2: Fetch & Extract Episode Data

Run the extraction script:

```bash
python ~/.claude/skills/podcast-digest/extract_xiaoyuzhou.py "<URL>" ./tmp/podcast_extract
```

Then read the extracted data:
- `./tmp/podcast_extract/episode_data.json` — structured metadata
- `./tmp/podcast_extract/shownotes.txt` — readable content

If the script fails, fallback: use WebFetch to load the URL directly and extract what you can from the page content.

### Step 3: Determine Content Source

Apply this priority chain (use the highest available):

| Priority | Source | Condition |
|----------|--------|-----------|
| 1 | User-provided transcript | User pasted text alongside URL |
| 2 | Show Notes (shownotes_text) | Length > 200 characters |
| 3 | Description | Fallback when shownotes are too short |

If using Priority 2 or 3 and content is < 50 characters total: generate a minimal summary noting "内容有限，仅基于节目简介生成".

### Step 4: Generate Structured Summary

Analyze the content source and produce the following sections. Write in Chinese, preserve English technical terms as-is on first mention with Chinese in parentheses.

**CRITICAL PRINCIPLE — "Extract Signal, Skip Noise"**:
- Podcast transcripts contain filler words, repeated points, tangents. Your job is to distill pure signal.
- Each topic must have concrete takeaways, not vague descriptions.
- BAD: "主播讨论了AI的未来发展" → GOOD: "主播认为2025年Agent将取代SaaS，核心论据是..."

#### Output Structure

```
1. TLDR（一句话概括）
   - One sentence, max 60 characters, capturing the episode's core value.

2. 主题大纲（Topic Outline）
   For each distinct topic/segment:
   - Topic title (concise, informative)
   - Estimated time range (based on text position ratio × total duration)
   - Core argument / key points (2-4 bullets)
   - If multi-speaker debate: list each speaker's position separately

3. 金句摘录（Golden Quotes）OR 关键论点摘录（Key Takeaways）
   - If vivid/quotable sentences exist: extract exact quotes
   - If content is dry/technical: downgrade to "关键论点摘录" — key argument extractions
   - Each entry: quote text + speaker (if identifiable) + estimated timestamp
   - No upper limit on count — extract all that are valuable

4. 高光片段推荐（Highlight Recommendations）
   - 3-6 recommended segments with time ranges
   - Each: time range + one-sentence reason to listen
   - Prioritize: debates, surprising insights, practical advice, memorable stories

5. 一句话总结（One-line Takeaway）
   - A single sentence the listener should remember
```

#### Time Estimation Method

When exact timestamps are not in the source text:
```
estimated_time = (character_position / total_characters) × total_duration_seconds
```
Format as `~MM:SS` or `~HH:MM:SS`. Always prefix with `~` to indicate approximation.

If show notes contain explicit timestamps (e.g., "05:30 话题一"), use those directly without `~`.

### Step 5: Generate HTML Output

Read [`podcast-template.html`](podcast-template.html) for the complete HTML structure and CSS styling.

Generate a self-contained HTML file:
1. Copy the CSS styling from the template exactly
2. Fill in each section with summary content from Step 4
3. Replace all `{{PLACEHOLDER}}` values with actual data
4. For multiple topics: repeat `.topic-card` blocks
5. For multiple quotes: repeat `.quote-block` blocks
6. For multiple highlights: repeat `.highlight-item` blocks
7. Set `{{GENERATION_DATE}}` to today's date

Save to `./outputs/{sanitized-title}-digest.html`

**Title sanitization**: Remove special chars, replace spaces with hyphens, truncate to 50 chars, keep Chinese characters.

### Step 6: Convert HTML to PDF

Try in order (stop at first success):

```bash
# Method 1: Playwright (preferred)
FULL_PATH=$(realpath ./outputs/{filename}.html)
npx playwright pdf "file://${FULL_PATH}" ./outputs/{filename}.pdf

# Method 2: Puppeteer (fallback)
node ~/.claude/skills/podcast-digest/html_to_pdf.js ./outputs/{filename}.html ./outputs/{filename}.pdf

# Method 3: If both fail, output HTML only
```

**Final output**: Report both file paths to the user.

## Error Handling (Silent Recovery)

| Scenario | Action |
|----------|--------|
| URL not accessible / script fails | Fallback to WebFetch; if also fails, STOP: "无法获取该节目数据，请检查链接" |
| Show Notes empty or < 50 chars | Use description; if also empty, generate minimal digest with note |
| Show Notes have no timestamp hints | Estimate all times using position-ratio method |
| Content exceeds context limits | Process in chunks, merge results |
| Transcript has ASR typos | Silently correct obvious errors in output |
| Multi-speaker with conflicting views | List each speaker's position under the topic |
| No quotable sentences found | Auto-switch section title to "关键论点摘录" |
| Non-AI topic | Summarize normally, no warning needed |
| Playwright PDF fails | Try Puppeteer; if also fails, deliver HTML only + inform user |
| Episode duration unknown | Use "时长未知" in header, skip time estimation, mark as "时间未知" |
| Podcast/host name unknown | Default: "未知播客" / "未知主播" |

## Few-Shot Examples

### GOOD Example (Correct Behavior)

**User**: 帮我总结这期播客 https://www.xiaoyuzhoufm.com/episode/67cd48aae924d4525a4f5d0d

**Claude** (executes silently, outputs):
- Runs extract script → reads data → generates structured digest
- TLDR: "本期探讨了多模态AI Agent的三种架构范式，核心结论是Tool-use模式将在2025年主导市场"
- Topic outline with 4 distinct themes, each with concrete bullets and ~time ranges
- 6 golden quotes with speaker attribution
- 4 highlight recommendations
- Delivers HTML + PDF in one go

### ANTI-PATTERN #1: Vague Summary (FORBIDDEN)

> "这期播客讨论了AI的最新发展，内容很丰富，值得一听。"

**Why wrong**: Zero substance. Reader learns nothing.

### ANTI-PATTERN #2: Interrupting Workflow (FORBIDDEN)

> "我已经获取了节目信息，共58分钟。需要我继续生成总结吗？"

**Why wrong**: Breaks atomic workflow. Never ask for intermediate confirmation.

### ANTI-PATTERN #3: Missing Time Estimates (FORBIDDEN)

> "主题一：AI Agent 的定义 \n 主题二：多模态技术"

**Why wrong**: Must include estimated time ranges for each topic.

### ANTI-PATTERN #4: Ignoring User Transcript (FORBIDDEN)

User provides URL + pasted transcript, but Claude only uses Show Notes.

**Why wrong**: User transcript is Priority 1. Always prefer it over Show Notes.

## Dependencies

```bash
# Python (for extraction script) — uses only stdlib, no pip install needed
python extract_xiaoyuzhou.py

# PDF generation (try in order)
# Option 1: npx playwright pdf (often pre-installed)
# Option 2: node html_to_pdf.js (requires puppeteer)
```

## File References

- [`extract_xiaoyuzhou.py`](extract_xiaoyuzhou.py) — Xiaoyuzhou page data extraction script
- [`podcast-template.html`](podcast-template.html) — HTML output template with podcast digest CSS styling
- [`html_to_pdf.js`](html_to_pdf.js) — Puppeteer-based HTML to PDF fallback script
