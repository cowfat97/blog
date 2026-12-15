"""Validate the built blog, including publication boundaries. See REFACTOR.md."""
import json
import re
from collections import Counter
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'a' and 'href' in attrs:
            self.targets.append(attrs['href'])
        elif tag in {'script', 'img'} and 'src' in attrs:
            self.targets.append(attrs['src'])
        elif tag == 'link' and attrs.get('rel') == 'stylesheet':
            self.targets.append(attrs['href'])


def verify(site):
    records = json.loads((site / 'assets/notes-index.json').read_text())
    assert records, 'Missing notes index'
    forbidden_names = {'.env', 'CLAUDE.md', 'AGENTS.md', 'hooks.py', 'mkdocs.yml', 'app.log'}
    for file in site.rglob('*'):
        assert file.name not in forbidden_names, f'Internal file published: {file}'
        assert not any(part in {'.obsidian', '.claude', '.git', 'scripts'} for part in file.relative_to(site).parts), file
    assert list((site / 'assets/stylesheets').glob('main.*.min.css')), 'Theme CSS missing'
    assert list((site / 'assets/javascripts').glob('bundle.*.min.js')), 'Theme JS missing'
    by_page = {(site / unquote(row['url'])).resolve(): row for row in records}
    counts = Counter(t for row in records for t in row['tags'])
    directory = (site / '标签/index.html').read_text()
    listing = re.findall(r'<a href="[^"]+\?tag=([^"]+)">[^<]+ <span>([0-9]+)</span>', directory)
    assert {parse_qs('tag=' + key)['tag'][0]: int(n) for key, n in listing} == counts, 'Tag counts differ'
    for row in records:
        target = site / unquote(row['url'])
        assert target.is_file() or (target / 'index.html').is_file(), f'Note URL missing: {row["url"]}'
        if not row.get('project'):
            continue
        page_html = (target / 'index.html').read_text()
        meta = re.search(r'<nav class="article-meta".*?</nav>', page_html, re.S)
        assert meta, row['path']
        links = Links()
        links.feed(meta.group())
        assert len(links.targets) == len(row['tags']) + 3, row['path']
        for href in links.targets:
            url = urlsplit(href)
            assert (target / unquote(url.path)).resolve() == (site / '文章').resolve(), href
            assert all(values == [row[key]] if key != 'tag' else values[0] in row['tags']
                       for key, values in parse_qs(url.query).items()), href
        related = re.search(r'<aside class="related-notes"[^>]*>.*?</aside>', page_html, re.S)
        if related:
            links = Links()
            links.feed(related.group())
            assert 1 <= len(set(links.targets)) == len(links.targets) <= 3
            for href in links.targets:
                other = by_page[(target / unquote(href)).resolve()]
                assert other != row and other['has_content'] and set(row['tags']) & set(other['tags']), href
    checked = 0
    for page in ['index.html', '文章/index.html', '专题/index.html', '标签/index.html', 'about/index.html', '文章/Ideas/index.html']:
        source = site / page
        parser = Links()
        parser.feed(source.read_text())
        for href in parser.targets:
            url = urlsplit(href)
            if url.scheme or url.netloc or not url.path:
                continue
            target = source.parent / unquote(url.path)
            assert target.is_file() or (target / 'index.html').is_file(), f'{page}: broken link {href}'
            checked += 1
    print(f'Built site verified: {len(records)} notes, {checked} local links/assets, theme assets and publication boundaries.')


if __name__ == '__main__':
    verify(Path(sys.argv[1] if len(sys.argv) > 1 else '../site').resolve())
