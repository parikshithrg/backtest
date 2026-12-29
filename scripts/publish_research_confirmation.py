#!/usr/bin/env python3
"""Seal only the verified read-only research report and explicit downloads."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/research-confirmation-20261228'
def main():
 sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 assert json.loads((OUT/'independent_verification.json').read_text())['status']=='PASS'
 for name,h in json.loads((OUT/'manifest.json').read_text())['original_pins'].items():assert sha(ROOT/name)==h,name
 names=['results.html','stock_scorecard.csv','stock_strategy_results.csv','prior_candidate_followthrough.csv','chance_stock_chance.csv','chance_calendar_support.json','costs_primary_stock_results.csv','costs_unresolved_claims.csv','shared_portfolio_cases.csv','shared_stock_results.csv','shared_unresolved_claims.csv','one-page-report.pdf','REPORT.md']
 (OUT/'publication.json').write_text(json.dumps({'schema':'READ_ONLY_RESEARCH_CONFIRMATION_PUBLICATION_V1','status':'COMPLETE_CONDITIONAL_RESEARCH','files':{n:sha(OUT/n) for n in names}},indent=2)+'\n')
 print('Sealed',len(names),'verified research artifacts.')
if __name__=='__main__':main()
