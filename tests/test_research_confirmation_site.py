import hashlib
import json
import unittest
from unittest.mock import patch
import test_site_service as base


class ResearchConfirmationSiteTests(unittest.TestCase):
    handler = base.SiteTests.handler

    def setUp(self):
        base.SiteTests.setUp(self)
        self.folder = self.root / 'outputs/research-confirmation-20261228'
        self.folder.mkdir(parents=True)
        artifacts = {'results.html': b'<html>Research confirmation</html>',
                     'one-page-report.pdf': b'%PDF-1.4\nfixture',
                     'stock_scorecard.csv': b'symbol,status\nALPHA,REVIEW\n'}
        for name, body in artifacts.items():
            (self.folder / name).write_bytes(body)
        (self.folder / 'publication.json').write_text(json.dumps({
            'status': 'COMPLETE_CONDITIONAL_RESEARCH',
            'files': {n: hashlib.sha256(b).hexdigest() for n, b in artifacts.items()}}))

    def test_report_pdf_and_csv_are_served_as_verified_downloads(self):
        with patch.object(base.site, 'ROOT', self.root):
            self.assertEqual(self.handler('/research/confirmation')['status'], 200)
            r = self.handler('/research/confirmation/one-page-report.pdf')
            self.assertEqual(r['status'], 200)
            self.assertEqual(r['extra']['download'], 'one-page-report.pdf')
            self.assertEqual(self.handler('/research/confirmation/stock_scorecard.csv')['status'], 200)

    def test_whitelist_and_integrity_remain_enforced(self):
        with patch.object(base.site, 'ROOT', self.root):
            self.assertEqual(self.handler('/research/confirmation/../MEMORY.md')['status'], 400)
            self.assertEqual(self.handler('/research/confirmation/unpublished.csv')['status'], 400)
            (self.folder / 'one-page-report.pdf').write_bytes(b'changed')
            self.assertEqual(self.handler('/research/confirmation/one-page-report.pdf')['status'], 400)
