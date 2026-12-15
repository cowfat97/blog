"""Public site generation. Design: REFACTOR.md."""
from __future__ import annotations

from collections import Counter
from html import escape
from urllib.parse import urlencode
from html.parser import HTMLParser
import json
import re
import subprocess
from pathlib import Path

import yaml
import markdown as markdown_parser
from mkdocs.structure.files import File
from mkdocs.utils import get_relative_url

ROOT = Path(__file__).resolve().parent.parent
PAGE_ROOTS = {'文章', '专题'}
ROOT_PAGES = {'标签/index.md', 'index.md', 'about.md', '公众号.md'}
INTERNAL = {'CLAUDE.md', 'AGENTS.md', 'README.md'}
ASSETS = {'.css', '.js', '.jpg', '.jpeg', '.png', '.svg', '.webp', '.gif', '.ico', '.avif'}
_records = []


def split_content(text):
    if text.startswith('---\n'):
        parts = text.split('\n---', 1)
        if len(parts) == 2:
            metadata = yaml.safe_load(parts[0][4:]) or {}
            if not isinstance(metadata, dict):
                raise ValueError('文章元数据必须是映射')
            return metadata, parts[1].lstrip('\n')
    return {}, text


def is_public(path, text=''):
    path = Path(path)
    if any(part.startswith('.') for part in path.parts) or path.name in INTERNAL:
        return False
    if path.parts[0] in {'Pic', '_components'}:
        return path.suffix.lower() in ASSETS
    if path.suffix != '.md' or not (path.as_posix() in ROOT_PAGES or path.parts[0] in PAGE_ROOTS):
        return False
    meta, _ = split_content(text)
    return meta.get('draft') is not True and meta.get('published') is not False


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def plain_text(body):
    parser = _TextExtractor()
    parser.feed(markdown_parser.markdown(body, extensions=['fenced_code', 'tables']))
    return re.sub(r'\s+', ' ', ' '.join(parser.parts).replace('[TOC]', '')).strip()


PROJECTS = {
    'Model': {'Inference': '推理', 'Training': '训练'},
    'Agent': {'Architecture': '架构', 'Memory': '记忆', 'Tool': '工具',
              'Planning': '规划', 'Evaluation': '评估'},
    'Embodied': {'Perception': '感知', 'Planning': '规划', 'Control': '控制', 'Simulation': '仿真'},
    'Archive': {item: item for item in ('Java', '数据库', '中间件', '计算机基础', '个人思考')},
}
TYPES = {'Theory': '原理', 'Tutorial': '教程', 'Experiment': '实验',
         'Practice': '实践', 'Reading': '阅读', 'Insight': '思考'}


def taxonomy(meta, path):
    folder = Path(path).parts[1]
    legacy = '思考' if folder == 'Ideas' else folder
    project, category, kind = (meta.get(key) for key in ('project', 'category', 'type'))
    tags = meta.get('tags', [])
    if not isinstance(tags, list) or not all(isinstance(t, str) and t.strip() == t and t for t in tags):
        raise ValueError(f'{path}: tags 应为非空字符串列表')
    if any(key in meta for key in ('project', 'category', 'type')):
        if project not in PROJECTS or category not in PROJECTS[project] or kind not in TYPES:
            raise ValueError(f'{path}: 项目、分类或文章类型不匹配')
        if not 2 <= len(tags) <= 5 or len(set(t.casefold() for t in tags)) != len(tags):
            raise ValueError(f'{path}: 每篇文章需 2 至 5 个不重复的标签')
    return dict(project=project or '', category=category or legacy, type=kind or '',
                tags=tags, legacy_category=legacy)


def related(record, records):
    tags = set(record['tags'])
    candidates = [row for row in records if row['path'] != record['path']
                  and row['has_content'] and tags.intersection(row['tags'])]
    return sorted(candidates, key=lambda row: (
        -len(tags.intersection(row['tags'])), row['project'] != record['project'],
        row['category'] != record['category'], row['title'].casefold(), row['path']))[:3]


def tag_directory(records):
    counts = Counter(tag for row in records for tag in row['tags'])
    groups = [('常用标签', 3, None), ('更多标签', 1, 3)]
    parts = [f'<div class="tag-directory"><p>{len(counts)} 个标签 · {len(records)} 篇笔记</p>']
    for title, low, high in groups:
        names = [t for t, n in counts.items() if n >= low and (high is None or n < high)]
        if not names:
            continue
        parts.append(f'<h2>{title}</h2><div class="tag-list">')
        for tag in sorted(names, key=lambda t: (-counts[t], t.casefold())):
            parts.append(f'<a href="../文章/?{urlencode({"tag": tag})}">{escape(tag)}'
                         f' <span>{counts[tag]}</span></a>')
        parts.append('</div>')
    return ''.join(parts) + '</div>'


def on_page_content(html, page, config, files):
    path = page.file.src_uri
    if path == '标签/index.md':
        return html.replace('<p>{{ tag_directory }}</p>', tag_directory(_records))
    record = next((r for r in _records if r['path'] == path), None)
    if not record or not record['project']:
        return html
    project, category = record['project'], record['category']
    library = get_relative_url('文章/', page.url)
    filters = [('project', project, project), ('category', category, PROJECTS[project][category]),
               ('type', record['type'], TYPES[record['type']])]
    links = []
    for key, value, label in filters:
        params = {key: value}
        if key == 'category':
            params['project'] = project
        links.append(f'<a href="{library}?{escape(urlencode(params))}">{escape(label)}</a>')
    tags = ''.join(f'<a href="{library}?{urlencode({"tag": t})}">#{escape(t)}</a>' for t in record['tags'])
    meta = ('<nav class="article-meta" aria-label="文章分类和标签"><div>' +
            ' / '.join(links) + f'</div><div class="tag-list">{tags}</div></nav>')
    if not record['has_content']:
        html += '<p>正文待补。</p>'
    title_end = html.find('</h1>')
    if title_end >= 0:
        pos = title_end + len('</h1>')
        html = html[:pos] + meta + html[pos:]
    else:
        html = meta + html
    suggestions = related(record, _records)
    if not suggestions:
        return html
    items = ''.join(f'<li><a href="{escape(get_relative_url(row["url"], page.url))}">'
                    f'{escape(row["title"])}</a></li>' for row in suggestions)
    return html + f'<aside class="related-notes" data-search-exclude><h2>相关文章</h2><ul>{items}</ul></aside>'


def note_title(path, meta, body):
    heading = re.search(r'^#\s+(.+)$', body, flags=re.M)
    return plain_text(str(meta.get('title') or (heading.group(1) if heading else Path(path).stem)))


def make_record(path, text, url):
    meta, body = split_content(text)
    title = note_title(path, meta, body)
    content = plain_text(body)
    summary = str(meta.get('description') or meta.get('summary') or content.removeprefix(title).strip()[:140] or '打开笔记查看内容。')
    return {'title': title, 'summary': summary, **taxonomy(meta, path),
            'has_content': bool(body.strip()),
            'url': url, 'text': content, 'path': path}


def _nav_tree():
    result = []
    groups = {}
    for file in sorted((ROOT / '文章').rglob('*.md')):
        path = file.relative_to(ROOT).as_posix()
        text = file.read_text(encoding='utf-8')
        if not is_public(path, text):
            continue
        if path == '文章/index.md':
            result.append(path)
            continue
        meta, body = split_content(text)
        fields = taxonomy(meta, path)
        project = fields['project'] or 'Archive'
        category = fields['category']
        if not fields['project']:
            category = {'思考': '个人思考', '408': '计算机基础'}.get(category, category)
            if category not in PROJECTS['Archive']:
                category = '未分类'
        pages = groups.setdefault((project, category), [])
        if file.name == 'index.md':
            pages.insert(0, path)
        else:
            title = re.sub(r'^\d+\.\d+[a-z]?[_ ]+', '', note_title(path, meta, body))
            pages.append({str(title): path})

    for project, categories in PROJECTS.items():
        labels = dict(categories)
        if project == 'Archive':
            labels['未分类'] = '未分类'
        sections = [{label: groups[project, key]} for key, label in labels.items()
                    if (project, key) in groups]
        if sections:
            result.append({project: sections})
    return result


def on_config(config):
    config['nav'] = [
        {'首页': 'index.md'}, {'笔记': _nav_tree()},
        {'专题': '专题/index.md'}, {'标签': '标签/index.md'}, {'关于': 'about.md'},
    ]
    return config


def on_files(files, config):
    global _records
    _records = []
    for file in list(files):
        # Theme assets come from the installed theme, outside the content root.
        if file.src_dir is None or Path(file.src_dir).resolve() != Path(config['docs_dir']).resolve():
            continue
        text = Path(file.abs_src_path).read_text(encoding='utf-8') if file.src_uri.endswith('.md') else ''
        if not is_public(file.src_uri, text):
            files.remove(file)
            continue
        if file.src_uri.startswith('文章/') and not file.src_uri.endswith('/index.md'):
            _records.append(make_record(file.src_uri, text, file.url))
    _records.sort(key=lambda r: r['title'].casefold())
    files.append(File.generated(config, 'assets/notes-index.json', content=json.dumps(_records, ensure_ascii=False)))
    return files


def cards(records):
    out = []
    for record in records:
        href = escape(record['url'], quote=True)
        out.append(f'<article class="note-card"><span class="eyebrow">{escape(record.get("project") or record["category"])}</span>'
                   f'<h3><a href="{href}">{escape(record["title"])}</a></h3>'
                   f'<p>{escape(record["summary"])}</p></article>')
    return '<div class="note-grid">' + ''.join(out) + '</div>'


def on_page_markdown(markdown, page, config, files):
    if page.file.src_uri != 'index.md':
        return markdown
    featured_paths = ['文章/LLM/Agent/Agent.md', '文章/LLM/Rag/RAG.md', '文章/Java/JVM/JVM 内存结构.md']
    lookup = {r['path']: r for r in _records}
    summaries = [
        ('Agent：工具、记忆与规划', '从 LLM 的能力边界出发，理解 Agent 为什么需要工具、记忆与规划。'),
        ('RAG：从文档到检索', '理解知识库问答的基本链路，以及文档处理、向量检索与生成之间的关系。'),
        ('JVM 内存结构', '梳理方法区、堆、栈、程序计数器和本地方法栈，建立内存结构的整体认识。'),
    ]
    featured = [dict(lookup[path], title=title, summary=summary) for path, (title, summary) in zip(featured_paths, summaries) if path in lookup]
    recent = []
    try:
        history = subprocess.run(['git', '-c', 'core.quotepath=false', 'log', '--format=', '--name-only', '--', '文章'],
                                 cwd=ROOT, capture_output=True, text=True, check=True, timeout=10)
        seen = set()
        for path in history.stdout.splitlines():
            if path in lookup and path not in seen:
                seen.add(path)
                recent.append(lookup[path])
                if len(recent) == 4:
                    break
    except (subprocess.SubprocessError, OSError):
        pass
    recent_markup = cards(recent) if recent else '<p>浏览笔记库，查看各领域的学习记录。</p>'
    return markdown.replace('{{ featured_notes }}', cards(featured)).replace('{{ recent_notes }}', recent_markup).replace('{{ note_count }}', str(len(_records)))
