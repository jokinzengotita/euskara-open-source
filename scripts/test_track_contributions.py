import unittest
from track_contributions import allowlist, render, ci_state, latest, inspect, summarize, discovery_candidates


class TrackerTests(unittest.TestCase):
    def test_allowlist(self):
        self.assertEqual(allowlist('[#1](https://github.com/Foo/Bar/pull/1)'), [('Foo/Bar', 1)])
        for md in ('', 'https://github.com/foo/opengym/pull/1', 'https://github.com/foo/bar/pull/1 https://github.com/Foo/Bar/pull/1', 'https://github.com/jokinzengotita/test/pull/1'):
            with self.assertRaises(ValueError):
                allowlist(md)

    def test_render_roundtrip(self):
        rows = [{'repo': 'Foo/Bar', 'number': 1, 'state': 'Merged'}, {'repo': 'Foo/Bar', 'number': 2, 'state': 'Open'}]
        md = render(rows, '2026-12-13')
        self.assertEqual(allowlist(md), [('Foo/Bar', 1), ('Foo/Bar', 2)])
        self.assertIn('| Merged | 1 |', md)
        self.assertIn('| Closed without merge | 0 |', md)

    def test_discovery(self):
        def pr(repo, n, title, author='jokinzengotita'):
            return {'html_url': f'https://github.com/{repo}/pull/{n}', 'title': title, 'user': {'login': author}}
        items = [pr('Foo/Bar', 1, 'Basque translation'), pr('Foo/Bar', 2, 'Spanish translation'),
                 pr('foo/bar', 2, 'Spanish translation'), pr('Foo/Bar', 3, 'Fix crash'),
                 pr('Foo/OpenGym', 4, 'Basque translation'), pr('jokinzengotita/test', 5, 'Basque translation'),
                 pr('Foo/Bar', 6, 'Basque translation', 'other')]
        self.assertEqual(discovery_candidates(items, [('Foo/Bar', 1)]), [('foo/bar', 2)])

    def test_ci(self):
        self.assertEqual(ci_state([], [], []), ['no_checks_reported'])
        self.assertEqual(ci_state([{'status': 'completed', 'conclusion': 'action_required'}], [{'state': 'success'}], []), ['action_required', 'success'])
        self.assertEqual(ci_state([{'status': 'completed', 'conclusion': 'failure'}], [], []), ['failure'])
        self.assertEqual(ci_state([], [{'state': 'pending'}], []), ['pending'])
        self.assertEqual(ci_state([{'status': 'completed', 'conclusion': 'skipped'}], [], []), ['neutral_or_skipped'])
        self.assertEqual(latest([{'id': 1, 'name': 'a'}, {'id': 2, 'name': 'a'}], lambda x: x['name'])[0]['id'], 2)

    def test_pr(self):
        data = {'number': 1, 'user': {'login': 'jokinzengotita'}, 'base': {'repo': {'private': False}}, 'state': 'open', 'merged': False, 'head': {'sha': 'a'*40}, 'mergeable': None, 'comments': 2, 'review_comments': 3}
        def get(path, *args):
            if path.endswith('/pulls/1'):
                return data
            if path.endswith('/reviews'):
                return [{'id': 1, 'user': {'login': 'maintainer'}, 'state': 'CHANGES_REQUESTED', 'submitted_at': '2026-12-13T10:00:00Z', 'body': 'untrusted text'}]
            return []
        row = inspect('Foo/Bar', 1, get)
        self.assertEqual(row['mergeability'], 'unknown')
        self.assertEqual(row['changes_requested'], 1)
        self.assertNotIn('untrusted text', repr(row))
        self.assertIn('Changed records: 0', summarize([row], [row]))
        data['merged'] = True
        self.assertEqual(inspect('Foo/Bar', 1, get)['state'], 'Merged')
        data['user']['login'] = 'other'
        with self.assertRaises(ValueError):
            inspect('Foo/Bar', 1, get)

    def test_optional_unavailable(self):
        def get(path, *args):
            if path.endswith('/pulls/1'):
                return {'number': 1, 'user': {'login': 'jokinzengotita'}, 'base': {'repo': {'private': False}}, 'state': 'open', 'head': {'sha': 'a'*40}}
            raise RuntimeError('denied')
        row = inspect('Foo/Bar', 1, get)
        self.assertEqual(row['ci'], ['unknown'])
        self.assertIsNone(row['reviews'])


if __name__ == '__main__':
    unittest.main()
