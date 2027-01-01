import sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'turbogen2-design-r4.2/scripts'),str(R/'turbogen2-design-r3-systems/scripts')]
import performance_r4_2 as P
P.use_inlet_loss(True)
