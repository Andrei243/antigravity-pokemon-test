# The female Saguarox: the male's script (saguarox.py, untouched) with three torn pale diamonds in a line down her front
# where he has one large one: Cacturne's females have theirs in a line, and his is pale already. Each is his diamond,
# outline, colours and all, smaller. Nothing else differs.
#   blender --background --factory-startup --python sculpts/saguaroxf.py -- <the export's Saguarox+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import sibling, args

sa = sibling("saguarox")
LINE = ((0.572, 0.05, 0.05), (0.463, 0.062, 0.055), (0.354, 0.05, 0.05))   # each one's height, and its half sizes
his_breast = sa.add_breast


def add_breast(k):
    his_breast(k)
    d = k.decals.pop()
    for z, a, c in LINE:
        k.decals.append(dict(d, c=np.array([0, d["c"][1], z]), half=(a, c)))


if __name__ == "__main__":
    sa.add_breast = add_breast
    sa.saguarox(*args())
