# The female Ursaring: the male's script (ursaring.py, untouched) through the kit's variant(), with longer fur over her
# shoulders: the fringe of flat tufts round them is his, by his own tuft() from the same roots, each a fifth longer
# (1.2 of his length). Nothing else differs.
#   blender --background --factory-startup --python sculpts/ursaringf.py -- <the export's Ursaring+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling

u = sibling("ursaring")
LONG = 1.2                                             # hers against his


def fringe(k):
    # ursaring.py's ring of tufts, open over the throat, every other one set a little higher and longer
    for i, a in enumerate(np.radians(np.linspace(40, 320, 15))):
        o = np.array([math.sin(a), -math.cos(a), 0])
        root = np.array([0, 0.0, 0.665]) + o * np.array([0.19, 0.15, 0]) + (0, 0, 0.012 * (i % 2))
        u.tuft(k, f"tuft{i}", root, o, (0, 0, -1), (0.1 + 0.015 * (i % 2)) * LONG, 0.034, 0.03, "body", u.FRINGE)


variant("ursaring", "ursaring", *args(), skip=("tuft*",), own=fringe)
