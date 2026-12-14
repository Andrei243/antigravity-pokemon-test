# The female Sudowoodo: the male's script (sudowoodo.py, untouched) through the kit's variant(), with a smaller twig
# on her head: the stalk and its knot as his, the two branches from the knot 0.72 of his length and a little thinner
# (her picture's fork is about 0.72 of his, the stalk the same). Nothing else differs.
#   blender --background --factory-startup --python sculpts/sudowoodof.py -- <the export's Sudowoodo+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, args

BROWN = "#C08756"     # his (sudowoodo.py builds as it is read, so his numbers are written here)
ROOT = np.array([0.0, 0.0, 0.875])
HIS = {"twigL": [(-0.05, 0.0, 0.9), (-0.095, 0.0, 0.915)], "twigR": [(0.035, 0.0, 0.915), (0.07, 0.0, 0.955)]}
SMALL = 0.72


def twigs(k):
    for name, pts in HIS.items():
        P = [ROOT] + [ROOT + (np.array(p) - ROOT) * SMALL for p in pts]
        k.add(name, tube([tuple(p) for p in P], [0.0165, 0.016, 0.016]), BROWN, "head")


variant("sudowoodo", None, *args(), skip=("twigL", "twigR"), own=twigs)
