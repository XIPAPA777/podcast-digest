#!/usr/bin/env python3
"""
extract_xiaoyuzhou.py — Fetch and extract structured data from xiaoyuzhoufm.com episode pages.
Usage: python extract_xiaoyuzhou.py <episode_url> [output_dir]
"""
import sys
import os
import json
import re
import urllib.request
import urllib.error
from html.parser import HTMLParser


class NextDataParser(HTMLParser):
    """Extract __NEXT_DATA__ JSON from HTML."""
    def __init__(self):
        super().__init__()
        self._capture = False
        self.data = None

    def handle_starttag(self, tag, attrs):
        if tag == 'script':
            if dict(attrs).get('id') == '__NEXT_DATA__':
                self._capture = True

    def handle_data(self, data):
        if self._capture:
            self.data = data

    def handle_endtag(self, tag):
        if tag == 'script' and self._capture:
            self._capture = False


def fetch_page(url):
    """Fetch page HTML content."""
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode('utf-8')


def extract_episode_data(html):
    """Parse __NEXT_DATA__ and extract episode information."""
    parser = NextDataParser()
    parser.feed(html)

    if not parser.data:
        return None

    try:
        next_data = json.loads(parser.data)
    except json.JSONDecodeError:
        return None

    props = next_data.get('props', {}).get('pageProps', {})
    episode = props.get('episode') or props.get('episodeData') or props

    if not episode or not episode.get('title'):
        return None

    podcast = episode.get('podcast', {})

    # Format duration
    dur = episode.get('duration', 0)
    h, m, s = dur // 3600, (dur % 3600) // 60, dur % 60
    duration_str = f"{h:02d}:{m:02d}:{s:02d}" if h > 0 else f"{m:02d}:{s:02d}"

    # Extract and clean shownotes
    shownotes_html = episode.get('shownotes', '')
    plain = re.sub(r'<[^>]+>', '', shownotes_html)
    for old, new in [('&nbsp;', ' '), ('&amp;', '&'), ('&lt;', '<'), ('&gt;', '>'), ('&#39;', "'"), ('&quot;', '"')]:
        plain = plain.replace(old, new)
    plain = re.sub(r'\n{3,}', '\n\n', plain).strip()

    description = episode.get('description', '')

    return {
        'title': episode.get('title', ''),
        'description': description,
        'shownotes_html': shownotes_html,
        'shownotes_text': plain,
        'duration_seconds': dur,
        'duration_formatted': duration_str,
        'pub_date': episode.get('pubDate', ''),
        'play_count': episode.get('playCount', 0),
        'favorite_count': episode.get('favoriteCount', 0),
        'comment_count': episode.get('commentCount', 0),
        'podcast_title': podcast.get('title', ''),
        'podcast_author': podcast.get('author', ''),
        'podcasters': [p.get('nickname', '') for p in podcast.get('podcasters', [])],
        'audio_url': episode.get('enclosure', {}).get('url', ''),
        'image_url': (episode.get('image') or {}).get('largePicUrl', ''),
        'episode_id': episode.get('eid', ''),
    }


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Usage: python extract_xiaoyuzhou.py <url> [output_dir]"}, ensure_ascii=False))
        sys.exit(1)

    url = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "./tmp/podcast_extract"
    os.makedirs(output_dir, exist_ok=True)

    if 'xiaoyuzhoufm.com/episode/' not in url:
        print(json.dumps({"error": "URL must be a xiaoyuzhoufm.com episode link"}, ensure_ascii=False))
        sys.exit(1)

    try:
        html = fetch_page(url)
    except Exception as e:
        print(json.dumps({"error": f"Failed to fetch page: {e}"}, ensure_ascii=False))
        sys.exit(1)

    data = extract_episode_data(html)
    if not data:
        print(json.dumps({"error": "Failed to extract episode data from page"}, ensure_ascii=False))
        sys.exit(1)

    data['source_url'] = url

    data_path = os.path.join(output_dir, "episode_data.json")
    with open(data_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    notes_path = os.path.join(output_dir, "shownotes.txt")
    with open(notes_path, "w", encoding="utf-8") as f:
        f.write(f"标题: {data['title']}\n")
        f.write(f"播客: {data['podcast_title']}\n")
        f.write(f"时长: {data['duration_formatted']}\n")
        f.write(f"发布: {data['pub_date']}\n")
        f.write(f"{'='*60}\n\n")
        f.write(data['shownotes_text'] or data['description'])

    content_src = "shownotes" if data['shownotes_text'] else "description"
    content_len = len(data['shownotes_text'] or data['description'])

    print(json.dumps({
        "status": "success",
        "title": data['title'],
        "podcast": data['podcast_title'],
        "duration": data['duration_formatted'],
        "content_source": content_src,
        "content_length": content_len,
        "output_dir": output_dir,
        "data_file": data_path,
        "notes_file": notes_path
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
