"""python -m tgcycle TG200 [--turbine-points -3] [--load 1.0] [--out envelope.csv]"""
import argparse
import csv

from . import Ambient, Machine, NoMatch, solve

a = argparse.ArgumentParser(description="Solve the 105-point rated envelope.")
a.add_argument("machine", choices=["TG200", "TG400"])
a.add_argument("--turbine-points", type=float, default=0, help="change in turbine efficiency, points")
a.add_argument("--compressor-points", type=float, default=0, help="change in compressor efficiency, points")
a.add_argument("--load", type=float, default=1, help="fraction of rated DC power")
a.add_argument("--out", help="write every point to this CSV file")
o = a.parse_args()

m = Machine.load(o.machine, d_eta_turbine=o.turbine_points / 100, d_eta_compressor=o.compressor_points / 100)
rows, failed = [], []
for ft in range(0, 20001, 1000):
    for dT in range(-20, 21, 10):
        try:
            rows.append(solve(m, Ambient(ft, dT), o.load))
        except (NoMatch, ValueError) as err:
            failed.append(str(err))
if o.out and rows:
    with open(o.out, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
print(f"{o.machine}: {sum(r['valid'] for r in rows)} of {len(rows) + len(failed)} points valid")
for r in rows:
    if (r["ft"], r["delta_C"]) in ((0, 0), (20000, 20)):
        print(f"{r['ft']:6.0f} ft {r['delta_C']:+3.0f} C  fuel {r['fuel_kg_h']:.2f} kg/h  T4 {r['T4_K']:.1f} K")
print(*failed, sep="\n")
