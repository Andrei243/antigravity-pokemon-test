# The female Meganium: the male's script (meganium.py, untouched) through the kit's variant(), with shorter feelers:
# the same two from the crown, curving up and back the same way, at 0.65 of his length (her picture's are about
# 0.6 of his), the round knobs at their tips as his. Nothing else differs.
#   blender --background --factory-startup --python sculpts/meganiumf.py -- <the export's Meganium+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, ell, tube, outward, sibling, args

m = sibling("meganium")
SHORT = 0.65


def feelers(k):
    """meganium.py's feelers() with every offset from the root shortened."""
    top = m.c.hit([(m.H, m.HR)], m.H, (0, 0.05, 1))
    length = 0.15                                        # as meganium() asks for his
    for s in (1, -1):
        b = top + (0.026 * s, 0.0, -0.012)
        offs = [np.array(o) * SHORT for o in ((0.02 * s, 0.03, 0.07), (0.04 * s, 0.09, 0.11),
                                              (0.05 * s, 0.15, length * 0.8))]
        pts = [b] + [b + o for o in offs]
        k.add(f"feeler{'R' if s > 0 else 'L'}", outward(tube(pts, [0.013, 0.012, 0.011, 0.011], seg=12, per=6)),
              m.YELLOW, "head", fuse=False, surface="leaf")
        k.add(f"knob{'R' if s > 0 else 'L'}", ell(pts[-1] + (0.008 * s, 0.012, 0.012), (0.022, 0.022, 0.028),
                                                     rot=(-35, 0, 0), sub=3), m.YELLOW, "head", fuse=False, surface="leaf")


variant("meganium", "meganium", *args(), skip=("feeler*", "knob*"), own=feelers)
