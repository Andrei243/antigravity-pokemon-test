# The female Murkrow: the male's script (murkrow.py, untouched) through the kit's variant(), with a smaller hat: the
# brim and the cap as his, the crown's four swept feathers 0.7 of his height over their roots and a little narrower
# (her picture's crown stands 0.69 as high over the brim as his; the brim is the same). Nothing else differs.
#   blender --background --factory-startup --python sculpts/murkrowf.py -- <the export's Murkrow+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, blade, args

NAVY = "#24396C"      # his (murkrow.py builds as it is read, so his numbers are written here)
HIS = [((0, -0.07, 0.58), (0.0, -0.06, 0.75), 0.07), ((0.03, -0.03, 0.58), (0.06, 0.06, 0.70), 0.055),
       ((-0.03, -0.03, 0.58), (-0.06, 0.06, 0.70), 0.055), ((0, -0.1, 0.575), (0.0, -0.17, 0.67), 0.045)]
LOW, NARROW = 0.7, 0.9


def crown(k):
    for i, (b, t, r) in enumerate(HIS):
        b, t = np.array(b), np.array(t)
        t = b + (t - b) * LOW
        r = r * NARROW
        m = b + (t - b) * 0.45 + np.array([0, 0.012, 0])
        k.add(f"crown{i}", blade([b, m, t], [r, r * 0.65, 0.003], (1, 0, 0) if i in (0, 3) else (0, 1, 0), 0.4),
              NAVY, "head", fuse=False)


variant("murkrow", None, *args(), skip=("crown*",), own=crown)
