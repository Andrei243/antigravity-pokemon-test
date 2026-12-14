# The female Octillery: the male's script (octillery.py, untouched) through the kit's variant(), with smaller suckers:
# the round yellow suckers on the curls of her tentacles are four fifths of his across (0.8), set at his places on the
# curl's outer face. Her head and everything else is his.
#   blender --background --factory-startup --python sculpts/octilleryf.py -- <the export's Octillery+f.glb> <out.glb>
# octillery.py builds as it is read, so the tentacles' line is written again here (its numbers and oriented() are
# octillery.py's), to find where the suckers sit.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, ell, args

YELLOW = "#F6CC3C"                                     # his suckers' colour
JOINTS = [(0.031, -0.054), (0.074, -0.011), (0.074, 0.051), (0.031, 0.094), (-0.031, 0.094), (-0.074, 0.051),
          (-0.074, -0.011), (-0.031, -0.054)]
SMALL = 0.8                                            # hers against his


def oriented(c, r, n):
    """octillery.py's: an ellipsoid of radii r whose local z is the direction n."""
    n = np.array(n, float); n /= np.linalg.norm(n)
    a = np.cross(n, (0, 0, 1.0)) if abs(n[2]) < 0.95 else np.cross(n, (1.0, 0, 0))
    a /= np.linalg.norm(a); b = np.cross(n, a)
    V, F = ell((0, 0, 0), r, sub=3)
    return V @ np.stack([a, b, n], axis=0) + np.array(c, float), F


def suckers(k):
    for i, (jx, jy) in enumerate(JOINTS):
        o = np.array([jx, jy - 0.02, 0.0]); o /= np.linalg.norm(o)
        z = np.array([0, 0, 1.0])
        reach = 0.25 if jy > 0.06 else 0.27
        p3, p4, p5 = (o * (reach - 0.045) + z * 0.046, o * reach + z * 0.085, o * (reach + 0.018) + z * 0.128)
        cc = o * (reach - 0.04) + z * 0.118
        for q, R in ((p3, 0.035), (p4, 0.028), (p5, 0.021)):
            nrm = q - cc; nrm /= np.linalg.norm(nrm)
            r = R * SMALL
            # at his place (his R is also the tentacle's own radius there, so it stands on the same surface), smaller
            k.add(f"sucker{i}", oriented(q + nrm * R * 0.85, (r * 0.95, r * 0.95, r * 0.3), nrm), YELLOW,
                  f"tentacle{i}", fuse=False)


variant("octillery", None, *args(), skip=("sucker*",), own=suckers)
