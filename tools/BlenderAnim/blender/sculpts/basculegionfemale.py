# The female Basculegion, built by basculegion.py's own function through the kit's variant(): the marks, the brows and
# the cloud of souls a pale sea green where the male's are crimson, her eye grey green, her body a warmer green, and
# larger curls of mist on the cloud.
#   blender --background --factory-startup --python sculpts/basculegionfemale.py -- <the export's Basculegion-Female.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, sibling, args

m = sibling("basculegion"); at, Q = m.at, m.Q
PALE, PALEDK, MIST = "#CFE8E2", "#8FBAB0", "#ECF6F3"


def curls(k):
    from sculptkit import tube, outward
    for s in (1, -1):
        for i, (x, y, r, z) in enumerate(((352, 250, 17, 0.088), (352, 308, 16, 0.088), (392, 284, 14, 0.080))):
            L = [(x + math.cos(t) * r * (1 - t / 9), y + math.sin(t) * r * (1 - t / 9)) for t in np.linspace(0, 6.6, 15)]; k.add(f"curl{s}{i}", outward(tube([at(u, v, z * s) for u, v in L], [2.0 * Q] + [3.4 * Q] * 13 + [1.6 * Q], seg=10, per=2)), PALEDK, "tail", fuse=False)


if __name__ == "__main__":
    variant("basculegion", "basculegion", *args(), recolor={m.PINK: PALE, m.PINKDK: PALEDK, m.MIST: MIST, m.RED: "#8C9C98", m.GREEN: "#4F7D63", m.GREENDK: "#335843"}, own=curls)
