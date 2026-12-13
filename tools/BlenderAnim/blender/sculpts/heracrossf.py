# The female Heracross: the male's script (heracross.py, untouched) through the kit's variant(), with her horn ending
# in a heart where his parts into a fork: his two barbed prongs are gone, and a flat heart of his blue stands on the
# top of the stem, square to the face, its point low on the stem and the stem's tip showing in the cleft between its
# lobes, as her picture has it. The heart is as wide as his fork and a little lower; the stem is his.
#   blender --background --factory-startup --python sculpts/heracrossf.py -- <the export's Heracross+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, slab, args

BLUE = "#4D86CB"                                       # his blue
BOTTOM = np.array([0.0, -0.165, 0.85])                 # the heart's point, on his stem
UP = np.array([0.0, -0.09, 1.045]) - BOTTOM            # up the stem to its tip (his last point)
WIDE, TALL = 0.125, 0.215                              # half the heart's width, and its height along the stem


def heart_outline(n=72):
    """A heart in (across, up): its point at (0, 0), its cleft between the lobes near the top."""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    x = 16 * np.sin(t) ** 3
    y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    return np.stack([x / 16 * WIDE, (y + 17) / 29 * TALL], axis=1)


def heart(k):
    k.add("heart", slab(heart_outline(), BOTTOM, (1, 0, 0), UP, 0.014), BLUE, "head", fuse=False, surface="shell")


variant("heracross", None, *args(), skip=("prong*", "barb*"), own=heart)
