import hashlib,json
from unittest.mock import patch
import unittest
import test_site_service as base

class MeanReversionSiteTests(unittest.TestCase):
    handler=base.SiteTests.handler
    def setUp(self):
        base.SiteTests.setUp(self);self.folder=self.root/'outputs/mean-reversion-20261228';self.folder.mkdir(parents=True)
        (self.folder/'results.html').write_bytes(b'<html>Mean reversion</html>');(self.folder/'research_candidates.csv').write_bytes(b'symbol,PF\nALPHA,0.5\n')
        pub=dict(status='COMPLETE_CONDITIONAL_RESEARCH',files={n:hashlib.sha256((self.folder/n).read_bytes()).hexdigest() for n in ['results.html','research_candidates.csv']});(self.folder/'publication.json').write_text(json.dumps(pub))
    def test_mean_reversion_has_separate_verified_report_and_csv(self):
        with patch.object(base.site,'ROOT',self.root):
            r=self.handler('/research/mean-reversion');self.assertEqual(r['status'],200);self.assertIn(b'Mean reversion',r['payload'])
            r=self.handler('/research/mean-reversion/research_candidates.csv');self.assertEqual(r['status'],200);self.assertEqual(r['extra']['download'],'research_candidates.csv')
            self.assertEqual(self.handler('/research/mean-reversion/../MEMORY.md')['status'],400)
            self.assertEqual(self.handler('/research/mean-reversion/unpublished.csv')['status'],400)
    def test_changed_mean_reversion_artifact_is_not_served(self):
        (self.folder/'results.html').write_bytes(b'changed')
        with patch.object(base.site,'ROOT',self.root):
            r=self.handler('/research/mean-reversion');self.assertEqual(r['status'],400);self.assertIn('integrity',r['payload']['error'])
