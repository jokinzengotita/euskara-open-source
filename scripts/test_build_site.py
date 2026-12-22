import unittest
from build_site import aggregate,page,STATES
class SiteTests(unittest.TestCase):
    def data(self):return {'schema':1,'prs':[{'repo':'private-name/hidden','number':i+1,'state':s,'body':'secret-token-xyz','head':'private-sha'} for i,s in enumerate(STATES)]}
    def test_counts(self):self.assertEqual(aggregate(self.data()),[3,1,1,1])
    def test_duplicate(self):
        d=self.data();d['prs'].append(d['prs'][0]);self.assertRaises(ValueError,aggregate,d)
    def test_invalid_state(self):
        d=self.data();d['prs'][0]['state']='unknown';self.assertRaises(ValueError,aggregate,d)
    def test_privacy(self):
        for l in ('eu','es','en'):
            h=page(l,aggregate(self.data()));self.assertNotIn('private-name',h);self.assertNotIn('secret-token',h);self.assertNotIn('private-sha',h);self.assertNotIn('https://',h);self.assertNotIn('<script',h);self.assertIn(f'<html lang="{l}">',h)
    def test_schema(self):self.assertRaises(ValueError,aggregate,{'schema':2,'prs':[]})
    def test_build_boundaries(self):
        import tempfile,json,hashlib
        from pathlib import Path
        from unittest.mock import patch
        import build_site as site
        with tempfile.TemporaryDirectory() as d:
            r=Path(d).resolve();(r/'brand').mkdir();(r/'tracking').mkdir();(r/'site').mkdir()
            (r/'tracking/status.json').write_text(json.dumps(self.data()));(r/'site/style.css').write_text('body{}');(r/'README.md').write_text('PRIVATE')
            b=b'<svg xmlns="http://www.w3.org/2000/svg"/>';(r/'brand/logo.svg').write_bytes(b);sha=hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
            with patch.object(site,'ASSETS',{'logo.svg':sha}):
                out=r/'output';site.build(r,out)
                self.assertEqual({p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file()},{'.nojekyll','assets/logo.svg','assets/style.css','index.html','es/index.html','en/index.html'})
                self.assertRaises(ValueError,site.build,r,out)
                (r/'brand/logo.svg').write_bytes(b'changed');self.assertRaises(ValueError,site.build,r,r/'out2')
                (r/'brand/logo.svg').unlink();(r/'brand/logo.svg').symlink_to(r/'README.md');self.assertRaises(ValueError,site.build,r,r/'out3')

class CoverageTest(unittest.TestCase):
    def test_title_counts(self):
        from build_site import coverage
        from track_contributions import title_languages
        self.assertEqual(title_languages('Basque and Spanish'), ['eu', 'es'])
        self.assertEqual(title_languages('Euskara'), ['eu'])
        self.assertEqual(title_languages('Fix bug'), [])
        item = dict(repo='A/B', state='Merged', title_languages=['eu','es'])
        rows = [item, dict(item, repo='a/b', title_languages=['es']), dict(item, state='Open')]
        self.assertEqual(coverage(dict(prs=rows)), [1,1,2])
        del item['title_languages']
        self.assertEqual(coverage(dict(prs=rows)), [1])
