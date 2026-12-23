# The female Lumifathom: the male's script (lumifathom.py, untouched) through the kit's variant(), with bigger lower
# fins: both pairs that hang under the body, plates and lights together, BIG of their size about their roots, each
# swung a little further out and up so that they hang little lower than his. Nothing else differs.
#   blender --background --factory-startup --python sculpts/lumifathomf.py -- <the export's Lumifathom+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Matrix, Vector
from sculptkit import variant, unit, args

BIG = 1.35
# each pair's root, the way it runs and the way it stands (add_fins), and the degrees hers is swung up in its own plane
FINS = {"lower": ((0.034, -0.02, 0.236), (0.72, 0.69, 0), (0.25, 0.0, 1), 4), "pelvic": ((0.022, 0.1, 0.236), (0.76, 0.65, 0), (0.18, 0.0, 1), 9)}


def fins(k):
    n = 0
    for p in k.parts:
        for name, (o, ex, up, swing) in FINS.items():
            if p["name"].startswith(name):
                m = np.array((1 if p["name"][-1] == "R" else -1, 1, 1)); ax = unit(*np.cross(ex, up))
                R = np.array(Matrix.Rotation(math.radians(swing), 3, Vector(ax)))
                p["V"] = (o + (p["V"] * m - o) @ R.T * BIG) * m; n += 1
    assert n == 26, f"the lower fins are {n} parts, not the 26 lumifathom.py lays"


if __name__ == "__main__":
    variant("lumifathom", "lumifathom", *args(), own=fins)
