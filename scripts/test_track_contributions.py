import unittest
from track_contributions import allowlist, render, ci_state, latest, inspect, summarize, discovery_candidates, automatic_title, refresh_rows, locale_only_files


class TrackerTests(unittest.TestCase):
    def test_allowlist(self):
        self.assertEqual(allowlist('[#1](https://github.com/Foo/Bar/pull/1)'), [('Foo/Bar', 1)])
        for md in ('', 'https://github.com/foo/opengym/pull/1', 'https://github.com/foo/bar/pull/1 https://github.com/Foo/Bar/pull/1', 'https://github.com/jokinzengotita/test/pull/1'):
            with self.assertRaises(ValueError):
                allowlist(md)

    def test_opengym_only_listed_localization(self):
        url = 'https://github.com/DuarteSantos8/openGym/pull/'
        self.assertEqual(allowlist(url + '1925'), [('DuarteSantos8/openGym', 1925)])
        with self.assertRaises(ValueError):
            allowlist(url + '1665')
        items = [{'html_url': url + n, 'title': 'Add Basque translation', 'user': {'login': 'jokinzengotita'}} for n in ('1925', '1665')]
        self.assertEqual(discovery_candidates(items, [], automatic=True), [('duartesantos8/opengym', 1925)])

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

    def test_automatic_title_is_narrow(self):
        for title in ('Add Basque translation', 'Add Spanish translation',
                      'feat(i18n): add Basque translation', 'Update Euskara translations',
                      'Add Basque (eu-ES) translation', 'feat(translations): add Spanish (es) translation',
                      'Complete and improve Spanish translations', 'Add missing Spanish Canvas label',
                      'Add TotalPercentageGraph translation in Spanish locale', 'Add Basque translations for WebRTC',
                      'feat: add Basque and Spanish translations'):
            self.assertTrue(automatic_title(title), title)
        for title in ('Fix Spanish translation and crash', 'Add French translation',
                      'Add translations', 'Fix crash', 'Add Basque support and features'):
            self.assertFalse(automatic_title(title), title)

    def test_automatic_verification(self):
        data = {'number': 1, 'user': {'login': 'jokinzengotita'},
                'base': {'repo': {'private': False, 'full_name': 'Foo/Bar'}},
                'title': 'Add Basque translation', 'state': 'closed', 'merged': True}
        def get(path, *args): return [] if path.endswith('/files') else data
        self.assertEqual(inspect('foo/bar', 1, get, automatic=True),
                         {'repo': 'Foo/Bar', 'number': 1, 'state': 'Merged', 'title_languages': ['eu']})
        for field, value in (('title', 'Fix crash'), ('user', {'login': 'other'}),
                             ('base', {'repo': {'private': True, 'full_name': 'Foo/Bar'}}),
                             ('base', {'repo': {'private': False, 'full_name': 'Wrong/Bar'}})):
            original = data[field]
            data[field] = value
            with self.assertRaises(ValueError):
                inspect('foo/bar', 1, get, automatic=True)
            data[field] = original

    def test_locale_file_fallback(self):
        for path in ('custom_components/x/translations/eu.json', 'lang/es-ES.ini',
                     'Resources/Resources.eu.resx', 'locales/eu/messages.po'):
            self.assertTrue(locale_only_files([{'filename': path}]), path)
        for path in ('src/main.py', 'src/es_client.ts', 'README.md', 'locale/fr.json'):
            self.assertFalse(locale_only_files([{'filename': path}]), path)
        self.assertFalse(locale_only_files([{'filename': 'eu.json'}, {'filename': 'src/main.py'}]))
        data = {'number': 1, 'user': {'login': 'jokinzengotita'},
                'base': {'repo': {'private': False, 'full_name': 'Foo/Bar'}},
                'title': 'Update eu.json', 'state': 'closed', 'merged': True,
                'changed_files': 1}
        def get(path, *args):
            return [{'filename': 'eu.json'}] if path.endswith('/files') else data
        self.assertEqual(inspect('foo/bar', 1, get, automatic=True)['state'], 'Merged')

    def test_register_automatic_and_keep_advisory(self):
        refs = [('Old/Repo', 1)]
        def lookup(repo, n, *, automatic=False):
            if repo == 'bad/repo': raise ValueError('not verified')
            return {'repo': repo, 'number': n, 'state': 'Merged' if not automatic else 'Open'}
        candidates = [('new/repo', 2), ('bad/repo', 3), ('other/repo', 4)]
        rows, summary = refresh_rows(refs, lookup, lambda _: (candidates, candidates[:2]))
        self.assertEqual(len(rows), 2)
        self.assertIn('1 automatically registered; 2 require inspection', summary)
        self.assertIn('1 lookup/verification failures', summary)
        self.assertNotIn('bad/repo', summary)
        self.assertIn('Manual review', summary)
        self.assertEqual(allowlist(render(rows, '2026-12-20')),
                         [('new/repo', 2), ('Old/Repo', 1)])
        again, _ = refresh_rows(allowlist(render(rows, '2026-12-20')), lookup,
                                lambda _: ([], []))
        self.assertEqual(len(again), 2)

    def test_discovery_failure_keeps_registered(self):
        def fail(_): raise OSError('offline')
        rows, summary = refresh_rows([('Old/Repo', 1)],
                                     lambda r, n: {'repo': r, 'number': n, 'state': 'Merged'}, fail)
        self.assertEqual(len(rows), 1)
        self.assertIn('Discovery unavailable', summary)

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
