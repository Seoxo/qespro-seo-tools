import unittest
from seo_audit import audit

class AuditTests(unittest.TestCase):
    def codes(self, html):
        return {i['code'] for i in audit(html)['issues']}
    def test_empty(self):
        self.assertIn('title_missing', self.codes(''))
        self.assertIn('h1_missing', self.codes(''))
    def test_good(self):
        self.assertEqual(self.codes('''<html lang="en"><head><title>A practical guide to HTML SEO</title><meta name="description" content="A guide to SEO."><meta name="viewport" content="width=device-width"><link rel="canonical" href="https://example.com/"></head><body><h1>Guide</h1><h2>Tips</h2><img src="decoration.png" alt=""></body></html>'''), set())
    def test_flags(self):
        codes = self.codes('<title>First title</title><title>Second title</title><meta name="robots" content="follow, NOINDEX"><h1>One</h1><h3>Three</h3><img src="a.png">')
        self.assertTrue({'title_duplicate','noindex','heading_jump','alt_missing'} <= codes)
    def test_entities(self):
        self.assertEqual(audit('<title>SEO &amp; accessibility</title>')['title'], 'SEO & accessibility')
    def test_canonical(self):
        self.assertIn('canonical_relative', self.codes('<link rel="canonical" href="/path">'))
        self.assertIn('canonical_relative', self.codes('<link rel="canonical" href="https:invalid">'))

if __name__ == '__main__':
    unittest.main()
