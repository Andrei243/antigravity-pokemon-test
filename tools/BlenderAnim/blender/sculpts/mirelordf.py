# The female Mirelord: the male's script (mirelord.py, untouched) through the kit's variant(), with smaller fins: the four
# lobes down her back and the leaf of a fin at her tail's end are each SMALL of his from the same roots, as thick as his.
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/mirelordf.py -- <the export's Mirelord+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, spline, unit, sibling, args

sibling("mirelord")
SMALL = 0.58
LOBES = ((0.165, 0.6), (0.18, 0.5), (0.188, 0.4), (0.186, 0.315))          # the lobes' roots (add_fins)
B, Z = unit(0.62, 0.78, 0), np.array([0, 0, 1.0]); N = np.cross(B, Z)       # the tail fin's plane


def line(*pts):
    return spline([np.array([0.235, 0.418, 0.0]) + B * u + Z * z for u, z in pts], n=49)


HIS = line((-0.12, 0.085), (-0.02, 0.085), (0.09, 0.118), (0.17, 0.19), (0.2, 0.275), (0.196, 0.345))
HERS = line((-0.06, 0.09), (0.01, 0.095), (0.08, 0.12), (0.14, 0.175), (0.165, 0.235), (0.163, 0.29))


def fins(k):
    def small(V, p, q):
        d = V - p; f = (d @ N)[:, None] * N
        return q + (d - f) * SMALL + f
    n = 0
    for p in k.parts:
        nm = p["name"]
        if nm in ("fin0", "fin1", "fin2", "fin3"):
            y, z = LOBES[int(nm[3])]; o = np.array([0.0, y, z])
            p["V"] = o + (p["V"] - o) * SMALL; n += 1
        elif nm == "pad":
            p["V"] = small(p["V"], np.repeat(HIS, 6, 0), np.repeat(HERS, 6, 0)); n += 1
        elif nm.startswith("vein"):
            m = (8, 15, 22, 29, 36)[int(nm[4:]) // 4]
            p["V"] = small(p["V"], HIS[m], HERS[m]); n += 1
    assert n == 25, n


if __name__ == "__main__":
    variant("mirelord", "mirelord", *args(), own=fins)
