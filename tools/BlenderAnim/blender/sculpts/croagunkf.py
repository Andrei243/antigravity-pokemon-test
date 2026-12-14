# The female Croagunk: the male's script (croagunk.py, untouched) through the kit's variant(), with the bands round
# her middle set higher: in her picture the black band, the pale band and the black line under it all stand about
# 0.011 higher on the body than his (the same widths). His three bands are painted over in his blue (a little past
# their soft edges, or a grey of his line shows under hers), then hers are
# painted the same way 0.011 higher; everything else is his.
#   blender --background --factory-startup --python sculpts/croagunkf.py -- <the export's Croagunk+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, inside

BLUE, BLACK, WHITE = "#3F6FD0", "#2A2C38", "#ECEEF0"        # his colours, as he writes them
UP = 0.011


def trunk(P):
    return inside(np.hypot(P[:, 0] / 0.104, (P[:, 1] - 0.0) / 0.12) - 1, 0.004)


def front(P):
    return inside(np.abs(np.arctan2(P[:, 0], -P[:, 1])) - 1.9, 0.02)


def bands(dz):
    """His three bands (croagunk.py's paints), raised by dz."""
    black = lambda P: inside(P[:, 2] - (0.29 + dz), 0.003) * inside((0.268 + dz) - P[:, 2], 0.003) * trunk(P)
    white = lambda P: (inside(P[:, 2] - (0.252 + dz), 0.003) * inside((0.17 + dz) - P[:, 2], 0.003) * trunk(P)
                       * front(P))
    line = lambda P: (inside(P[:, 2] - (0.172 + dz), 0.0025) * inside((0.162 + dz) - P[:, 2], 0.0025) * trunk(P)
                      * front(P))
    return black, white, line


def own(k):
    # his bands covered a little past their soft edges, so no grey of them is left under hers
    k.paint(lambda P: inside(P[:, 2] - 0.297, 0.003) * inside(0.261 - P[:, 2], 0.003) * trunk(P), BLUE)
    k.paint(lambda P: inside(P[:, 2] - 0.262, 0.003) * inside(0.153 - P[:, 2], 0.003) * trunk(P)
            * inside(np.abs(np.arctan2(P[:, 0], -P[:, 1])) - 1.95, 0.02), BLUE)
    black, white, line = bands(UP)
    k.paint(black, BLACK)
    k.paint(white, WHITE)
    k.paint(line, BLACK)


variant("croagunk", None, *args(), own=own)
