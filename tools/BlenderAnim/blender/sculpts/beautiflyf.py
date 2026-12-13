# The female Beautifly: the male's script (beautifly.py, untouched) through the kit's variant(), with smaller red spots
# on her great wings: the long red mark by the tip is a little over half his length (his runs 0.25 to 0.35 out along
# the wing, hers 0.25 to 0.306, from the same inner end, as her picture has it) and a little narrower, and the small
# one nearer the root is four fifths of his. The red of the small lower wings, and everything else, is his.
#   blender --background --factory-startup --python sculpts/beautiflyf.py -- <the export's Beautifly+f.glb> <out.glb>
# beautifly.py builds as it is read; its marks are flat plates in the wing's plane, laid here with the kit's slab() in
# the same plane (his flat() keeps the up direction as he gives it, slab() squares it to the outward one, so a point's
# coordinates are turned into slab()'s before it is laid: the same place on the wing).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, slab, unit, args

RED = "#DE2A4A"                                        # his red
WO = np.array([0.03, 0.035, 0.335])                    # the wings' root (his)
EX, EZ = unit(1.0, 0.22, 0.0), unit(0.0, 0.08, 1.0)    # his wing's outward and up
C = float(EX @ EZ)
S = math.sqrt(1 - C * C)


def oval(c, a, b, turn=0.0, n=36):
    """beautifly.py's: an oval in the wing's plane, turned by degrees."""
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    ct, st = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    x, y = a * np.cos(th), b * np.sin(th)
    return np.stack([c[0] + x * ct - y * st, c[1] + x * st + y * ct], axis=1)


def on_wing(p):
    """A point (along EX, along his EZ) as slab() lays it (along EX, along EZ squared to EX)."""
    return np.stack([p[:, 0] + p[:, 1] * C, p[:, 1] * S], axis=1)


def spots(k):
    k.add("red0", slab(on_wing(oval((0.278, 0.258), 0.028, 0.017, turn=-8)), WO, EX, EZ, 0.0125), RED, "wing{s}",
          fuse=False, mirror=True)
    k.add("red1", slab(on_wing(oval((0.125, 0.195), 0.0224, 0.0112, turn=38)), WO, EX, EZ, 0.0125), RED, "wing{s}",
          fuse=False, mirror=True)


variant("beautifly", None, *args(), skip=("red0", "red1"), own=spots)
