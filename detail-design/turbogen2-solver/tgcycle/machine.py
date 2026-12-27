"""Machine data, ambient conditions and the speed schedule."""
from copy import deepcopy
from dataclasses import dataclass
from json import loads
from math import sqrt
from pathlib import Path

from .maps import interp1

FT = [0, 5000, 10000, 15000, 20000]
STATIC_T_R = [518.67, 500.84, 483.03, 465.22, 447.41]
STATIC_P_PSIA = [14.696, 12.228, 10.108, 8.297, 6.759]


@dataclass(frozen=True)
class Ambient:
    """Static inlet at zero flight speed, on the breakpoints of the MATLAB model."""
    altitude_ft: float
    isa_offset_C: float

    def __post_init__(self):
        if not 0 <= self.altitude_ft <= FT[-1]:
            raise ValueError("altitude must be between 0 and 20,000 ft")

    @property
    def T_R(self):
        return interp1(FT, STATIC_T_R, self.altitude_ft) + 1.8 * self.isa_offset_C

    @property
    def P_psia(self):
        return interp1(FT, STATIC_P_PSIA, self.altitude_ft)


class Machine:
    """One rating. Efficiency changes are absolute, so -0.03 is three points lower."""

    def __init__(self, data, d_eta_turbine=0.0, d_eta_compressor=0.0):
        self.data = data
        self.name = data["name"]
        self.design = data["design"]
        self.compressor = data["compressor"]
        self.turbine = data["turbine"]
        self.electrical = data["electrical"]
        self.d_eta_turbine = d_eta_turbine
        self.d_eta_compressor = d_eta_compressor

    @classmethod
    def load(cls, name, **changes):
        path = Path(__file__).parent / "data" / f"{name}.json"
        return cls(loads(path.read_text()), **changes)

    def with_compressor(self, PR, eta):
        """Same machine with replacement pressure ratio and efficiency tables."""
        data = deepcopy(self.data)
        data["compressor"].update(PR=PR, eta=eta)
        return Machine(data, self.d_eta_turbine, self.d_eta_compressor)

    def speed_fraction(self, ambient):
        d = self.design
        s = d["sea_speed_fraction"]
        f = (s + (1 - s) * ambient.altitude_ft / 20000) * sqrt(ambient.T_R / d["reference_inlet_R"])
        return max(d["min_speed_fraction"], f)

    def shaft_drag_W(self, rpm):
        n = rpm / self.design["speed_rpm"]
        return self.design["drag_N2_W"] * n ** 2 + self.design["drag_N3_W"] * n ** 3
