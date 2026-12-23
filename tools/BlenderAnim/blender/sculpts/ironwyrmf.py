# The female Ironwyrm: the male's script (ironwyrm.py, untouched) through the kit's variant(), with two teeth more: broad
# square ones that stand side by side at the front of her jaw, up over the lip of the snout, as the game's own older
# sculpt gives Steelix's female. All of his crooked teeth are there. Nothing else differs.
#   blender --background --factory-startup --python sculpts/ironwyrmf.py -- <the export's Ironwyrm+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, hull, sibling, args

ir = sibling("ironwyrm")


def teeth(k):
    # his head has been grown about O by the time these are laid, so they are grown here
    P = [(x, y, z) for x, y0, y1, z in ((0.006, -0.29, -0.332, -0.118), (0.048, -0.268, -0.31, -0.118), (0.009, -0.3, -0.342, -0.032), (0.047, -0.28, -0.321, -0.032)) for y in (y0, y1)]
    P += [(0.014, -0.336, -0.022), (0.042, -0.32, -0.022), (0.014, -0.304, -0.022), (0.042, -0.29, -0.022)]      # its top's edge, worn
    k.add("square", hull([ir.O + np.array(p) * ir.BIG for p in P], merge=2), "#DDD3B4", "jaw", fuse=False, mirror=True, surface="shell")


if __name__ == "__main__":
    variant("ironwyrm", "ironwyrm", *args(), own=teeth)
