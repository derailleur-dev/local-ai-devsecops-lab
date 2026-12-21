"""Offline acceptance checks for the public research package."""
import re
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class Document(HTMLParser):
    def __init__(self, text):
        super().__init__(); self.refs=[]; self.ids=[]; self.images=[]; self.feed(text)
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        for key in ('src','href'):
            if key in a: self.refs.append((tag,key,a[key]))
        if tag=='img': self.images.append(a)

class PublicSiteTests(unittest.TestCase):
    def test_site_exists(self):
        self.assertTrue((ROOT/'index.html').is_file(), 'Public page must exist')
    def test_sections_and_status(self):
        text=(ROOT/'index.html').read_text(); doc=Document(text)
        for name in ('lab','proxmox','pipeline','implementation','team','hotfix','evaluation','sources'):
            self.assertIn(name,doc.ids)
        self.assertEqual(len(doc.ids),len(set(doc.ids)))
        self.assertIn('Deployed to the local lab environment',text)
        self.assertIn('Deployment status is owner-confirmed',text)
        self.assertNotIn('not yet deployed',text)
        for name in ('README.md','CASE_STUDY.md'):
            content=(ROOT/name).read_text()
            self.assertNotIn('not yet deployed',content)
            self.assertNotIn('CI/CD is proposed',content)
        self.assertIn('16 cores / 32 threads',text)
        self.assertIn('AI is advisory',text)
    def test_local_assets_and_anchors(self):
        doc=Document((ROOT/'index.html').read_text())
        for tag,key,ref in doc.refs:
            if ref.startswith(('https://','mailto:')):
                self.assertEqual(key,'href','No remote runtime assets')
                continue
            if ref.startswith('#'): self.assertIn(ref[1:],doc.ids)
            else: self.assertTrue((ROOT/ref.split('#')[0]).is_file(),ref)
        self.assertGreaterEqual(len(doc.images),4)
        for image in doc.images: self.assertTrue(image.get('alt'))
    def test_diagrams_are_valid_and_accessible(self):
        files=list((ROOT/'assets/diagrams').glob('*.svg'))
        self.assertEqual(len(files),4)
        ns={'s':'http://www.w3.org/2000/svg'}
        for path in files:
            svg=ET.parse(path).getroot()
            self.assertIsNotNone(svg.find('s:title',ns)); self.assertIsNotNone(svg.find('s:desc',ns))
    def test_privacy_and_no_placeholders(self):
        for path in ROOT.rglob('*'):
            if not path.is_file() or path.suffix not in ('.html','.css','.svg','.md'): continue
            text=path.read_text()
            for pattern in (r'192\.168\.\d+\.\d+',r'/home/hermes/',r'BEGIN .*PRIVATE KEY',r'ghp_[A-Za-z0-9]+',r'(?i)lorem ipsum'):
                self.assertIsNone(re.search(pattern,text),str(path))
    def test_case_study_not_tutorial(self):
        text=(ROOT/'index.html').read_text()
        for phrase in ('Why I chose this approach','How the design took shape','Intended use in a development team'):
            self.assertIn(phrase,text)
        for name in ('PUBLISHING.md','IMPLEMENTATION.md'):
            self.assertFalse((ROOT/name).exists(),name)
        for name in ('index.html','README.md','CASE_STUDY.md'):
            content=(ROOT/name).read_text()
            for phrase in ('Upload instructions','Settings → Pages','python3 -m http.server','Implementation guide'):
                self.assertNotIn(phrase,content)
    def test_future_research(self):
        text=(ROOT/'index.html').read_text()
        self.assertIn('future',Document(text).ids)
        for name in ('index.html','README.md','CASE_STUDY.md'):
            content=(ROOT/name).read_text()
            for phrase in ('GitHub','GitLab','auto-remediation','style guide'):
                self.assertIn(phrase,content)
            self.assertIsNone(re.search(r'\b(?:we|our|us|ourselves)\b',content,re.I))
        for phrase in ('Could it run in a company cloud environment?','Exploring suggested and automatic fixes','Developing a useful team style guide','How I would expand the research'):
            self.assertIn(phrase,text)
    def test_plain_language_account(self):
        text=(ROOT/'CASE_STUDY.md').read_text()
        for phrase in ('continuous integration and continuous delivery','virtual machines','false alarm','regression test','pull request','auto-remediation'):
            self.assertIn(phrase,text)
        for phrase in ('p50/p95/p99','adjudicated','immutable digest','idempotent','ephemeral'):
            self.assertNotIn(phrase,text)
    def test_model_in_use(self):
        for name in ('index.html','README.md','CASE_STUDY.md'):
            content=(ROOT/name).read_text()
            self.assertIn('Qwen/Qwen3.8-27B',content)
            self.assertNotIn('Qwen3.8-27B, the label supplied during planning',content)
    def test_documents(self):
        for name in ('README.md','CASE_STUDY.md','.nojekyll','.gitignore'):
            self.assertTrue((ROOT/name).is_file(),name)

if __name__=='__main__': unittest.main()