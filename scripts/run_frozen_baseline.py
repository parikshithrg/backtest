"""Explicit next-step CLI. Never imported or executed by the admission audit."""
import sys,json,argparse,hashlib
from pathlib import Path
from decimal import Decimal
from fractions import Fraction
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write
from backtests.conditional_baseline import run_first_baseline

def serial(value):
 if isinstance(value,Decimal):return str(value)
 if isinstance(value,Fraction):return dict(numerator=value.numerator,denominator=value.denominator)
 if isinstance(value,dict):return {k:serial(v) for k,v in value.items()}
 if isinstance(value,(list,tuple)):return [serial(v) for v in value]
 return value

def main():
 parser=argparse.ArgumentParser(description='Run the fixed receipt-admitted conditional baseline, all scenarios.')
 parser.add_argument('--output',default='outputs/first-baseline-run-v1/result.json')
 args=parser.parse_args();output=(R/args.output).resolve()
 if not output.is_relative_to(R/'outputs'):raise ValueError('Study output must remain inside project outputs')
 result=run_first_baseline(R/'outputs/baseline-admission-20261220/admission_release.json',root=R)
 prereg=R/'outputs/baseline-admission-20261220/combined/trial_preregistration.json'
 result['trial_id']='RELIANCE_SMA20_50_FIXED_FIRST_V1'
 result['trial_preregistration_sha256']=hashlib.sha256(prereg.read_bytes()).hexdigest()
 immutable_write(output,encoded(serial(result)))
 print(json.dumps(dict(output=str(output),scenario_ids=list(result['results']),conditional_model_only=True,strict_historical_reconstruction_certified=False)))
if __name__=='__main__':main()
