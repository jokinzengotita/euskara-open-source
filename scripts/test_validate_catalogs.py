import json
from pathlib import Path
import tempfile
import unittest
import subprocess
import validate_catalogs as v

class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
    def pair(self,a,b,**kw):
        for n,x in [('en.json',a),('eu.json',b)]:
            (self.root/n).write_bytes(x if isinstance(x,bytes) else json.dumps(x,ensure_ascii=True).encode())
        return v.validate(self.root,'en.json','eu.json',**kw)
    def code(self,r,c):
        self.assertIn(c,[i['code'] for i in r['issues']])
    def test_valid(self):
        r=self.pair({'x':'Hello {name} {name} `API` [%key:foo%] https://example.org','y':[True,2,None]}, {'x':'Kaixo {name} {name} `API` [%key:foo%] https://example.org','y':[True,2,None]})
        self.assertEqual(r['status'],'STRUCTURAL_PASS')
        self.assertEqual(r['candidate_bytes']['sha256'],v.hashlib.sha256((self.root/'eu.json').read_bytes()).hexdigest())
    def test_duplicate(self):
        self.assertEqual(self.pair({'x':'A'},b'{"x":"B","x":"C"}')['status'],'BLOCKED')
    def test_invalid_inputs(self):
        for data in (b'\xff',b'{"x": NaN}',b'[]',b'{broken',b'\xef\xbb\xbf{}'):
            with self.subTest(data=data): self.assertEqual(self.pair({},data)['status'],'BLOCKED')
    def test_keys_types(self):
        r=self.pair({'x':1,'y':'a','z':False},{'x':True,'y':'','a':'a'})
        for c in ('missing_key','unexpected_key','type_mismatch','empty_translation'): self.code(r,c)
    def test_partial(self):
        self.assertEqual(self.pair({'x':'A','y':'B'},{'x':'C'},partial=True)['status'],'STRUCTURAL_PASS')
        self.assertEqual(self.pair({'x':'A'},{'y':'B'},partial=True)['status'],'BLOCKED')
    def test_placeholders(self):
        self.code(self.pair({'x':'{a} {a}'},{'x':'{a}'}),'named_placeholder_mismatch')
        self.code(self.pair({'x':'%s %d'},{'x':'%d %s'}),'printf_placeholder_mismatch')
        self.assertEqual(self.pair({'x':'%1$s %2$d'},{'x':'%2$d %1$s'})['status'],'STRUCTURAL_PASS')
    def test_complex(self):
        r=self.pair({'x':'{n, plural, one {one} other {many}}'},{'x':'{n, plural, one {one} other {many}}'})
        self.assertEqual(r['status'],'REVIEW_REQUIRED')
    def test_literals(self):
        r=self.pair({'x':'`API` [%key:a%] https://a.example [x](/a)'},{'x':'`APIA` [%key:b%] https://b.example [x](/b)'})
        for c in ('inline_code_mismatch','ha_reference_mismatch','url_mismatch','markdown_link_mismatch'): self.code(r,c)
    def test_format(self):
        r=self.pair({'x':' <b>**a**</b>\n'},{'x':'a'})
        for c in ('html_markup_changed','markdown_marker_changed','edge_whitespace_changed','control_spacing_changed'): self.code(r,c)
    def test_unicode(self):
        self.code(self.pair({'x':'A'},{'x':'a\u200b'}),'invisible_character_changed')
        self.code(self.pair({'x':'A'},{'x':'e\u0301'}),'non_nfc_text')
        self.code(self.pair({'é':'A','e\u0301':'B'},{'é':'C','e\u0301':'D'}),'key_normalization_collision')
        self.code(self.pair({'A':'A','a':'B'},{'A':'C','a':'D'},casefold=True),'key_normalization_collision')
        self.code(self.pair({'x':'A'},{'x':'\ud800'}),'unpaired_surrogate')
    def test_paths(self):
        self.pair({'a':'A'},{'a':'B'})
        (self.root/'link.json').symlink_to(self.root/'eu.json')
        (self.root/'directory').mkdir()
        (self.root/'directory'/'candidate.json').write_text('{}')
        (self.root/'alias-directory').symlink_to(self.root/'directory',target_is_directory=True)
        for x in ('link.json','alias-directory/candidate.json','../outside.json','en.json',str(self.root/'eu.json')):
            with self.subTest(path=x):
                result=v.validate(self.root,'en.json',x)
                self.assertEqual(result['status'],'BLOCKED',result)
                self.code(result,'input_blocked')
        self.assertIn('symlinks',v.validate(self.root,'en.json','link.json')['issues'][0]['detail'])
        self.assertIn('symlinks',v.validate(self.root,'en.json','alias-directory/candidate.json')['issues'][0]['detail'])
    def test_root_ancestor_alias(self):
        # Reproduce macOS /var -> /private/var on any POSIX runner.
        real=self.root/'real'; real.mkdir()
        catalog=real/'worktree'; catalog.mkdir()
        alias=self.root/'alias'; alias.symlink_to(real,target_is_directory=True)
        (catalog/'en.json').write_text('{"x":"Hello"}',encoding='utf-8')
        (catalog/'eu.json').write_text('{"x":"Kaixo"}',encoding='utf-8')
        result=v.validate(alias/'worktree','en.json','eu.json')
        self.assertEqual(result['status'],'STRUCTURAL_PASS',result)
        (catalog/'link.json').symlink_to(catalog/'eu.json')
        blocked=v.validate(alias/'worktree','en.json','link.json')
        self.assertEqual(blocked['status'],'BLOCKED',blocked)
        self.assertIn('symlinks',blocked['issues'][0]['detail'])
        # The same alias must work with a pinned Git source.
        def git(*args):
            return subprocess.check_output(['git','-C',str(catalog),*args],stderr=subprocess.DEVNULL,text=True).strip()
        git('init','-q'); git('add','en.json')
        git('-c','user.name=Test','-c','user.email=test@example.invalid','-c','commit.gpgsign=false','commit','-qm','fixture')
        pinned=v.validate(alias/'worktree','en.json','eu.json',base=git('rev-parse','HEAD'))
        self.assertEqual(pinned['status'],'STRUCTURAL_PASS',pinned)
        self.assertTrue(pinned['source_base_verified'],pinned)
    def test_base(self):
        self.pair({'x':'A'},{'x':'B'})
        def git(*a):return subprocess.check_output(['git','-C',str(self.root),*a],stderr=subprocess.DEVNULL,text=True).strip()
        git('init','-q');git('add','en.json');git('-c','user.name=Test','-c','user.email=test@example.invalid','-c','commit.gpgsign=false','commit','-qm','fixture')
        base=git('rev-parse','HEAD')
        self.assertTrue(v.validate(self.root,'en.json','eu.json',base=base)['source_base_verified'])
        (self.root/'en.json').write_text('{}')
        self.assertEqual(v.validate(self.root,'en.json','eu.json',base=base)['status'],'BLOCKED')
    def test_arrays(self):
        self.code(self.pair({'x':[1,2]},{'x':[1]}),'array_length_mismatch')
        self.code(self.pair({'x':1},{'x':2}),'non_string_value_changed')

if __name__=='__main__':unittest.main()
