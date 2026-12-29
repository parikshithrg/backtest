from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'src'))
from backtests.research_costs import run
if __name__=='__main__':run(root,root/'outputs/research-confirmation-20261228/costs',2)
