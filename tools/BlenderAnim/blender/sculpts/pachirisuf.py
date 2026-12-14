# The female Pachirisu: the male's script (pachirisu.py, untouched) through the kit's variant(), with a shorter blue
# stripe on her head: in her picture its point comes down the brow only about half as far toward the eyes. His point
# begins 30 degrees above the front of the head (seen from the side, about the head's centre) and widens to its full
# 0.05 at 82; hers begins at 46 and widens to the same 0.05 at the same place, so between the ears and behind them
# the stripe is his. Nothing else differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/pachirisuf.py -- <the export's Pachirisu+f.glb> <out.glb>
# The stripe is paint, so own() lays two last coats: his white over his point (a hair wider than it), then her point.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, inside, args

WHITE, BLUE = "#F6F7FB", "#5EC3E6"                       # pachirisu.py's
H = np.array([0, -0.02, 0.42])                           # its head's centre
HR = np.array([0.13, 0.112, 0.106])
START = 46.0                                             # her point's tip; his at 30


def front(P):
    d = P - H
    a = np.degrees(np.arctan2(d[:, 2], -d[:, 1])) % 360
    near = (np.linalg.norm(d / (HR * 1.25), axis=1) < 1) * (P[:, 2] > 0.3) * (a < 82)
    return a, near


def point(P, tip, more=0.0):
    a, near = front(P)
    w = 0.05 * np.clip((a - tip) / (82 - tip), 0, 1) ** 0.85
    return inside(np.abs(P[:, 0]) - w - more, 0.0022) * near * (a > tip - 4 * (more > 0))


def shorter(k):
    k.paint(lambda P: point(P, 30.0, 0.003), WHITE)
    k.paint(lambda P: point(P, START), BLUE)


variant("pachirisu", None, *args(), own=shorter)
