# The female Milotic: the male's script (milotic.py, untouched) through the kit's variant(), with longer pink fins
# falling from behind her eyes: his line from the same root, carried on down past his ends (z 0.37) to about 0.2, so
# each fin is some 1.35 times as long, a little broader toward its end (0.064 at most for his 0.056), and its two torn
# points longer with it. Her picture has them hang over the front of the coil, so the line leans forward and out as it
# goes down (y -0.175, x 0.23 at its end), keeping the fin in front of the coil's surface. Nothing else differs.
#   blender --background --factory-startup --python sculpts/miloticf.py -- <the export's Milotic+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, blade, unit, args

HAIR = "#EE6A80"                                     # as the male writes it
FACE = unit(0.45, -1, 0)


def fins(k):
    pts = np.array([(0.045, -0.07, 0.785), (0.07, -0.07, 0.72), (0.1, -0.09, 0.62), (0.135, -0.11, 0.52),
                    (0.165, -0.125, 0.43), (0.19, -0.142, 0.34), (0.21, -0.16, 0.265), (0.23, -0.175, 0.2)])
    k.add("hair", blade(pts, [0.024, 0.04, 0.052, 0.058, 0.062, 0.064, 0.064, 0.062], FACE, 0.22), HAIR, "head",
          fuse=False, mirror=True)
    e0 = pts[-1]
    for n_, (dx, dz) in enumerate([(-0.026, -0.085), (0.03, -0.06)]):
        e = e0 + np.array([dx * 1.25, -0.012 - 0.004 * n_, dz])
        k.add(f"hairtip{n_}", blade([e0 + np.array([dx, -0.004, 0.035]), e], [0.033, 0.004], FACE, 0.22), HAIR, "head",
              fuse=False, mirror=True)


variant("milotic", None, *args(), skip=("hair", "hairtip*"), own=fins)
