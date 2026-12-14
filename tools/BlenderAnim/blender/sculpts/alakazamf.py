# The female Alakazam: the male's script (alakazam.py, untouched) through the kit's variant(), with a much shorter
# moustache: in place of his long gold ribbons drooping out over the shoulders, each side a short ribbon from under
# the nose out beside the snout, widening, that ends in a frayed tuft of five short points fanned out and up.
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/alakazamf.py -- <the export's Alakazam+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, blade, args

GOLD = "#D9A630"
# the ribbon starts where his does (alakazam.py's first point), under the nose
RIBBON = [(0.012, -0.242, 0.872), (0.055, -0.236, 0.862), (0.1, -0.222, 0.866), (0.142, -0.205, 0.884)]
RWIDE = [0.012, 0.017, 0.021, 0.025]
# the tuft: points fanned from the ribbon's end, (angle from out toward up in degrees, length)
TUFT = [(-40, 0.045), (-5, 0.066), (25, 0.074), (55, 0.068), (85, 0.05)]


def moustache(k):
    end = np.array(RIBBON[-1])
    parts = [blade(RIBBON, RWIDE, (0, 1, 0), 0.45)]
    for a, L in TUFT:
        t = math.radians(a)
        d = np.array([math.cos(t), 0.35 * math.cos(t), math.sin(t)])
        d /= np.linalg.norm(d)
        parts.append(blade([tuple(end - d * 0.012), tuple(end + d * L * 0.5), tuple(end + d * L)],
                           [0.013, 0.008, 0.0015], (0, 1, 0), 0.45))
    for i, shape in enumerate(parts):
        k.add(f"moustache{i}", shape, GOLD, "head", fuse=False, mirror=True)


variant("alakazam", None, *args(), skip=("moustache",), own=moustache)
