"""Compare the port with the archived MATLAB results. Run: python -m unittest"""
import csv
import unittest
from pathlib import Path

from tgcycle import Ambient, Machine, gas, solve

REF = Path(__file__).parent / "reference"
SAME = "rpm fuel_kg_h T4_K Pt_kW Pc_kW T3_K mixed_K PRt etaT air_kg_s PRc T5_K Rline etaC C_Nc T_Nc".split()


def read(name):
    with open(REF / name, encoding="utf-8-sig") as f:
        return [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]


class AgainstMatlab(unittest.TestCase):
    def compare(self, result, ref, names, where, tol=1e-6):
        for mine, theirs in names.items():
            self.assertLess(abs(result[mine] / ref[theirs] - 1), tol, (where, mine))

    def test_rated_envelope(self):
        for name in ("TG200", "TG400"):
            m, rows = Machine.load(name), read(f"{name}_envelope.csv")
            self.assertEqual(len(rows), 105)
            for r in rows:
                s = solve(m, Ambient(r["ft"], r["delta_C"]))
                self.assertTrue(s["valid"])
                self.compare(s, r, {**{n: n for n in SAME}, "line_A": "ac_A", "torque_Nm": "torque_Nm"},
                             (name, r["ft"], r["delta_C"]))

    def test_part_load(self):
        """These references came from a separate simplex search in MATLAB."""
        for name in ("TG200", "TG400"):
            m, rows = Machine.load(name), read(f"{name}_steady.csv")
            self.assertEqual(len(rows), 19)
            for r in rows:
                s = solve(m, Ambient(r["ft"], r["delta_C"]), r["load_frac"])
                self.compare(s, r, {n: n for n in ("rpm", "fuel_kg_h", "T4_K", "Pt_kW", "Pc_kW", "air_kg_s", "line_A")},
                             (name, r["ft"], r["delta_C"], r["load_frac"]))

    def test_other_compressor_map(self):
        """Same solver with the fixed diffuser-loss map, a second set of 105 points."""
        for name in ("TG200", "TG400"):
            a = read(f"{name}_fixed_loss.csv")
            grid = lambda c: [[a[i * 21 + j][c] for j in range(21)] for i in range(12)]
            m = Machine.load(name).with_compressor(grid("PR"), grid("eta"))
            for r in read(f"{name}_fixed_results.csv"):
                s = solve(m, Ambient(r["ft"], r["delta_C"]))
                self.compare(s, r, {n: n for n in ("fuel_kg_h", "T4_K", "etaC", "PRc", "Rline", "PRt")},
                             (name, r["ft"], r["delta_C"]))

    def test_gas_inverses(self):
        for far in (0, 0.01, 0.03):
            for T in range(420, 3000, 37):
                self.assertAlmostEqual(gas.h2t(gas.t2h(T, far), far), T, places=6)
                self.assertAlmostEqual(gas.sp2t(gas.pt2s(40, T, far), 40, far), T, places=6)


if __name__ == "__main__":
    unittest.main()
