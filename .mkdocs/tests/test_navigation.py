"""Project and category navigation must retain every public note exactly once."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from test_hooks import hooks


class NavigationTests(unittest.TestCase):
    def navigation(self, articles):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name, text in articles.items():
                path = root / '文章' / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding='utf-8')
            with patch.object(hooks, 'ROOT', root):
                return hooks.on_config({})['nav'][1]['笔记']

    def test_projects_follow_taxonomy_not_folders(self):
        def note(project, category, title='', body=''):
            return (f'---\nproject: {project}\ncategory: {category}\ntype: Theory\n'
                    f'tags: [one, two]\ntitle: {title}\n---\n{body}')

        files = {
            'index.md': '# 笔记库',
            'LLM/1.2a_入门.md': note('Model', 'Inference', body='# 1.2 入门'),
            'LLM/agent.md': note('Agent', 'Tool', '工具调用', '# Body'),
            'LLM/train.md': note('Model', 'Training', '预训练'),
            'Ideas/index.md': '# 个人思考',
            'Ideas/笔记.md': note('Archive', '个人思考'),
        }
        expected = [
            '文章/index.md',
            {'Model': [{'推理': [{'入门': '文章/LLM/1.2a_入门.md'}]},
                       {'训练': [{'预训练': '文章/LLM/train.md'}]}]},
            {'Agent': [{'工具': [{'工具调用': '文章/LLM/agent.md'}]}]},
            {'Archive': [{'个人思考': ['文章/Ideas/index.md', {'笔记': '文章/Ideas/笔记.md'}]}]},
        ]
        self.assertEqual(self.navigation(files), expected)
        self.assertEqual(self.navigation(dict(reversed(files.items()))), expected)

    def test_legacy_and_unpublished_notes(self):
        result = self.navigation({
            'Java/集合/List.md': '# Old',
            'legacy.md': '# Legacy',
            'Java/secret.md': '---\ndraft: true\n---\n# Draft',
            'Ideas/index.md': '---\npublished: false\n---\n# Hidden',
            'README.md': '# Internal',
        })
        self.assertEqual(result, [{'Archive': [
            {'Java': [{'Old': '文章/Java/集合/List.md'}]},
            {'未分类': [{'Legacy': '文章/legacy.md'}]},
        ]}])
