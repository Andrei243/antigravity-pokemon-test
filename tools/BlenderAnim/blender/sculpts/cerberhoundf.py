# The female Cerberhound: the male's script (cerberhound.py, untouched) with shorter horns on all three heads: the ram's
# horns of the great head and the two on each of the side heads, about half his length, from the same roots and as thick there,
# ribbed at his pitch and so with fewer ribs. The ears, laid with the horns in his script, are his. Nothing else differs.
#   blender --background --factory-startup --python sculpts/cerberhoundf.py -- <the export's Cerberhound+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import tube, spline, sibling, args

ce = sibling("cerberhound")
SHORT = 0.55                                 # the side heads' horns, of his length
RAM = np.array([0.52, 0.64, 0.64]), 0.78     # the ram's horns: his curl drawn in across, back and up, and how much of it she has (half his length)
his_horns = ce.Hound.horns


def horns(self):
    # his lines (cerberhound.py's Hound.horns) drawn in to their roots
    his_horns(self)
    self.b.k.parts[:] = [p for p in self.b.k.parts if not p["name"].startswith("horn" + self.tag)]
    if self.great:
        L = [(0.4, 0.05, 0.62), (0.58, 0.16, 1.25), (0.98, 0.55, 1.72), (1.5, 1.08, 1.6), (1.82, 1.4, 1.02), (1.84, 1.36, 0.42), (1.72, 1.14, 0.05)]
        n, ribs, at, R, a, c, seg = 64, 11, [0, 0.3, 0.6, 0.85, 1], [0.34, 0.325, 0.26, 0.15, 0.02], 0.93, 0.12, 14
    else:
        L = [(0.4, 0.0, 0.62), (0.62, 0.0, 1.05), (0.74, -0.04, 1.42), (0.6, -0.1, 1.82)]
        n, ribs, at, R, a, c, seg = 28, 4, [0, 0.5, 1], [0.3, 0.215, 0.02], 0.94, 0.1, 12
    size, part = RAM if self.great else (SHORT, 1.0)
    L = np.array(L); L = spline(spline(L[0] + (L - L[0]) * size, n=n)[:round(n * part)], n=n); t = np.linspace(0, 1, n)
    saw = (t * max(round(ribs * SHORT), 3)) % 1.0
    self.add("horn", tube(L, np.interp(t, at, R) * (a + c * saw), seg=seg, per=1), ce.BONE, pair=True, bone="head" if self.great else None, surface="shell")


if __name__ == "__main__":
    ce.Hound.horns = horns
    ce.cerberhound(*args())
