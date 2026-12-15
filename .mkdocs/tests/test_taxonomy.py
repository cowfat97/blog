"""Regression tests for article metadata and generated navigation."""
import unittest
from test_hooks import hooks


class TaxonomyTests(unittest.TestCase):
    def record(self, name, tags, body='Content'):
        return hooks.make_record(
            f'文章/LLM/{name}.md',
            f'---\nproject: Model\ncategory: Inference\ntype: Experiment\ntags: {tags}\n---\n{body}',
            f'文章/LLM/{name}/',
        )

    def test_project_is_independent_of_folder(self):
        row = self.record('a', '[vLLM, 并发]')
        self.assertEqual((row['project'], row['category'], row['legacy_category']),
                         ('Model', 'Inference', 'LLM'))
        self.assertEqual(row['tags'], ['vLLM', '并发'])
        self.assertNotIn('vLLM', row['text'])

    def test_reject_malformed_metadata(self):
        for tags in ['vLLM', '[vLLM, VLLM]', '[a, b, c, d, e, f]', '[a, 4]', '[a, " "]']:
            with self.subTest(tags=tags), self.assertRaises(ValueError):
                self.record('a', tags)
        with self.assertRaises(ValueError):
            hooks.make_record('文章/LLM/a.md', '---\nproject: Model\ncategory: Tool\n---\n# A', 'a/')

    def test_related_excludes_self_empty_and_unrelated(self):
        rows = [self.record('a', '[x, y]'), self.record('b', '[x, z]'),
                self.record('c', '[x, y]'), self.record('d', '[x, y]', ''),
                self.record('e', '[p, q]')]
        self.assertEqual(hooks.related(rows[0], rows), [rows[2], rows[1]])

    def test_directory_counts_and_escapes(self):
        rows = [self.record('a', '["C++", "a&b"]'), self.record('b', '["C++", "<i>"]')]
        markup = hooks.tag_directory(rows)
        self.assertIn('tag=C%2B%2B', markup)
        self.assertIn('&lt;i&gt;', markup)
        self.assertIn('a&amp;b', markup)
        self.assertIn('>2</', markup)
