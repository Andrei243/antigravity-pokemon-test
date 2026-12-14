# The female Abomasnow: the male's script (abomasnow.py, untouched) through the kit's variant(), with longer fur down
# her chest: in her picture the shaggy apron of white strips round her front and sides hangs from the same place as his
# and about a third further down, its points as broad. His apron ("fringe") is left out and hers made as his is, a
# third longer; where it hangs past his chest it follows the wider belly under it (his "low") so it lies on the body
# and doesn't sink into it. Everything else is his.
#   blender --background --factory-startup --python sculpts/abomasnowf.py -- <the export's Abomasnow+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sheet

STRIP = "#E0E8F1"                # his strips' colour, as he writes it
LONGER = 1.33


def apron(u, v):
    a = np.radians(-118 + 236 * u)
    zb = 0.465 - 0.075 * (1 - np.abs(2 * ((u * 6.5 + 0.5) % 1) - 1)) ** 1.2
    zb = 0.565 + (zb - 0.565) * LONGER
    z = 0.565 + (zb - 0.565) * v
    # his chest ("mid", as he follows it) or the belly under it ("low"), whichever stands further out
    m = np.sqrt(np.clip(1 - ((z - 0.46) / 0.205) ** 2, 0.25, 1))
    lo = np.sqrt(np.clip(1 - ((z - 0.27) / 0.235) ** 2, 0, 1))
    rx = np.maximum(0.225 * m, 0.265 * lo)
    ry = np.maximum(0.19 * m, 0.225 * lo)
    f = 0.96 + 0.13 * v
    return np.stack([rx * f * np.sin(a), -ry * f * np.cos(a) + 0.01 * (0.265 * lo > 0.225 * m), z], -1)


def own(k):
    k.add("fringe", sheet(apron, 130, 10, 0.016), STRIP, "body", fuse=False)


variant("abomasnow", None, *args(), skip=("fringe",), own=own)
