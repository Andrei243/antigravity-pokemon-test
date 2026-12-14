# The female Wooper: the male's script (wooper.py, untouched) through the kit's variant(), with smaller gills: each
# stalk 0.78 of his length (her picture's are about 100 pixels to his 130) with one pair of branches about its middle
# where his has two. Nothing else differs.
#   blender --background --factory-startup --python sculpts/wooperf.py -- <the export's Wooper+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, unit, args

LILAC = "#C8A6E4"     # his (wooper.py builds as it is read, so his numbers are written here)
SHORT = 0.78


def gills(k):
    for s in (1, -1):
        sd = "R" if s > 0 else "L"
        root, his_tip = np.array([0.112 * s, 0.01, 0.31]), np.array([0.232 * s, 0.01, 0.33])
        tip = root + (his_tip - root) * SHORT
        k.add(f"gill{sd}", tube([root, (root + tip) / 2 + np.array([0, 0, 0.006]), tip], [0.016, 0.012, 0.004]), LILAC,
              f"ear{sd}", fuse=False)
        b = root + (tip - root) * 0.5 + np.array([0, 0, 0.003])
        for side, f in ((1, 1.0), (-1, 0.82)):
            d = unit(0.55 * s, 0.0, 0.85 * side)
            k.add(f"branch{sd}0{side}", tube([b, b + d * 0.042 * f], [0.008, 0.003]), LILAC, f"ear{sd}", fuse=False)


variant("wooper", None, *args(), skip=("gill*", "branch*"), own=gills)
