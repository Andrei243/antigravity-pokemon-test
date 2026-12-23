# The female Coccinova: the male's script (coccinova.py, untouched) through the kit's variant(), with shorter feelers: the
# same two from the same roots, as thick as his and bent the same way, SHORT of his length, each to its star, the star a
# little smaller so that it stands clear of her head. Nothing else differs.
#   blender --background --factory-startup --python sculpts/coccinovaf.py -- <the export's Coccinova+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, slab, unit, outward, sibling, args

co = sibling("coccinova")
SHORT, STAR = 0.5, 0.036              # her feelers' length, of his; her star's reach (his 0.043)


def feelers(k):
    # his calls (coccinova.py's add_body), her length
    A = np.array([co.H + p for p in ((0.046, -0.02, 0.088), (0.06, -0.026, 0.125), (0.085, -0.04, 0.152), (0.112, -0.055, 0.158))])
    A = A[0] + (A - A[0]) * SHORT
    k.add("feeler", outward(tube(A, [0.0135, 0.0125, 0.0115, 0.0105], seg=10, per=5)), co.PLATE, "head", fuse=False, mirror=True)
    for s, nm in ((1, "R"), (-1, "L")):
        c = A[-1] * (s, 1, 1) + np.array([0.012 * s, -0.008, 0.006])
        q = [(STAR * (1 if i % 2 == 0 else 0.52) * math.cos(t), STAR * (1 if i % 2 == 0 else 0.52) * math.sin(t)) for i, t in enumerate(np.radians(90 + 36 * np.arange(10) + 8 * s))]
        n = unit(0.52, -0.85, 0.1) if s > 0 else unit(0.3, -0.95, 0.1)
        ex = unit(*np.cross((0, 0, 1.0), n))
        k.add(f"star{nm}", slab(q, c, ex, np.cross(n, ex), 0.022), co.SPOT, "head", fuse=False, glow=co.SPOT)


if __name__ == "__main__":
    variant("coccinova", "coccinova", *args(), skip=("feeler", "starR", "starL"), own=feelers)
