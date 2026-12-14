# The female Finneon: the male's script (finneon.py, untouched) through the kit's variant(), with her bigger lower
# tail fins: in her picture only the small lower lobe of each tail fin has grown (about a third taller and a little
# wider, its pink spot with it), the great upper lobes are his. His lower lobes and their spots ("lobelow",
# "spotlow", each side) are spread in the fin's own plane from the tail's root by SHARE, as thick as his.
#   blender --background --factory-startup --python sculpts/finneonf.py -- <the export's Finneon+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args

T0 = np.array([0.004, 0.21, 0.19])                       # his tail fins' root
TILT = math.radians(26)
EX, EZ = np.array([0.0, 1.0, 0.0]), np.array([math.sin(TILT), 0.0, math.cos(TILT)])     # his fins' plane
SHARE = 1.22


def own(k):
    for p in k.parts:
        if p["name"] in ("lobelowR", "lobelowL", "spotlowR", "spotlowL"):
            m = np.array([1.0 if p["name"].endswith("R") else -1.0, 1, 1])
            o, ex, ez = T0 * m, EX * m, EZ * m
            d = p["V"] - o
            a, b = d @ ex, d @ ez
            p["V"] = p["V"] + np.outer(a * (SHARE - 1), ex) + np.outer(b * (SHARE - 1), ez)


variant("finneon", None, *args(), own=own)
