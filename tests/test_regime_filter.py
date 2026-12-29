from copy import deepcopy
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path
import unittest
from backtests.regime_filter import build_benchmark, eligibility, load_benchmark


def rows(n=210):
    return [dict(session=(date(2000,1,1)+timedelta(days=i)).isoformat(),close=str(100+i),all_version_closes_agree=True) for i in range(n)]


class RegimeFilterTests(unittest.TestCase):
    def test_exact_rolling_and_warmup(self):
        data=rows();b=build_benchmark(data);a=b['by_session']
        self.assertEqual(a[data[198]['session']]['state'],'UNKNOWN')
        r=a[data[199]['session']]
        self.assertTrue(r['allowed']);self.assertEqual(Fraction(r['sma200_numerator'],r['sma200_denominator']),Fraction(399,2))
        r=a[data[200]['session']]
        self.assertEqual(Fraction(r['sma200_numerator'],r['sma200_denominator']),Fraction(401,2))
    def test_equality_is_not_bullish(self):
        data=rows(200)
        for r in data:r['close']='100.00'
        r=build_benchmark(data)['by_session'][data[-1]['session']]
        self.assertFalse(r['allowed']);self.assertEqual(r['state'],'NOT_BULLISH')
    def test_gate_lags_one_completed_stock_session(self):
        data=rows();g=eligibility([r['session'] for r in data],build_benchmark(data))
        self.assertFalse(g[data[199]['session']]['allowed'])
        self.assertTrue(g[data[200]['session']]['allowed'])
        self.assertEqual(g[data[200]['session']]['source_session'],data[199]['session'])
    def test_future_mutations_do_not_change_past_gates(self):
        data=rows();a=eligibility([r['session'] for r in data],build_benchmark(data));other=deepcopy(data)
        for r in other[205:]:r['close']='0.01'
        b=eligibility([r['session'] for r in other],build_benchmark(other))
        for row in data[:206]:self.assertEqual(a[row['session']],b[row['session']])
    def test_missing_exact_source_does_not_forward_fill(self):
        data=rows();stock=[r['session'] for r in data];b=build_benchmark(data[:-1]);g=eligibility(stock+[str(date(2000,1,1)+timedelta(days=210))],b)
        self.assertEqual(g[stock[-1]]['state'],'BULLISH')
        self.assertEqual(g[str(date(2000,1,1)+timedelta(days=210))]['state'],'UNKNOWN')
        del b['by_session'][stock[205]];g=eligibility(stock,b)
        self.assertEqual(g[stock[206]]['state'],'UNKNOWN')
    def test_current_day_close_cannot_gate_same_day(self):
        data=rows();a=build_benchmark(data);data[-1]['close']='0.01';b=build_benchmark(data)
        day=data[-1]['session'];stock=[r['session'] for r in data]
        self.assertEqual(eligibility(stock,a)[day],eligibility(stock,b)[day])
    def test_invalid_or_conflicting_source_refused(self):
        for value in ['NaN','Infinity','0','-1']:
            data=rows();data[-1]['close']=value
            with self.assertRaises(ValueError):build_benchmark(data)
        data=rows();data[-1]['all_version_closes_agree']=False
        with self.assertRaises(ValueError):build_benchmark(data)
        data=rows();data[-1]['session']=data[0]['session']
        with self.assertRaises(ValueError):build_benchmark(data)
    def test_preserved_benchmark_loads_with_provenance(self):
        root=Path(__file__).resolve().parents[1];b=load_benchmark(root)
        self.assertEqual(b['summary']['source_dates'],6685);self.assertEqual(b['summary']['source_through'],'2026-11-20')
        self.assertFalse(b['provenance']['historical_publication_certified']);self.assertEqual(len(b['provenance']['candidate_sha256']),64)

if __name__=='__main__':unittest.main()
