import hashlib,json
from pathlib import Path
from unittest.mock import patch
import unittest
import test_site_service as base

class FourArmSiteTests(unittest.TestCase):
    handler=base.SiteTests.handler
    def setUp(self):
        base.SiteTests.setUp(self)
        self.folder=self.root/'outputs/four-arm-trend-20261228';self.folder.mkdir(parents=True)
        self.body=b'<html>Conditional research</html>';(self.folder/'results.html').write_bytes(self.body)
        (self.folder/'stock_scorecard.csv').write_bytes(b'symbol,PF\nALPHA,0.5\n')
        m=dict(status='COMPLETE_CONDITIONAL_RESEARCH',files={n:hashlib.sha256((self.folder/n).read_bytes()).hexdigest() for n in ['results.html','stock_scorecard.csv']})
        (self.folder/'publication.json').write_text(json.dumps(m))
    def test_published_report_and_csv_routes_are_read_only_and_bounded(self):
        with patch.object(base.site,'ROOT',self.root):
            r=self.handler('/research/four-arm-trend');self.assertEqual(r['status'],200);self.assertEqual(r['payload'],self.body)
            r=self.handler('/research/four-arm-trend/stock_scorecard.csv');self.assertEqual(r['status'],200);self.assertEqual(r['extra']['download'],'stock_scorecard.csv')
            self.assertEqual(self.handler('/research/four-arm-trend/../MEMORY.md')['status'],400)
            self.assertEqual(self.handler('/research/four-arm-trend/unpublished.csv')['status'],400)
    def test_changed_report_is_blocked_after_publication(self):
        (self.folder/'results.html').write_bytes(b'changed output')
        with patch.object(base.site,'ROOT',self.root):
            r=self.handler('/research/four-arm-trend');self.assertEqual(r['status'],400);self.assertIn('integrity',r['payload']['error'])
