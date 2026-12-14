# The female Roserade: the male's script (roserade.py, untouched) through the kit's variant(), with a longer leaf of
# a cape: in her picture its toothed point hangs lower behind her legs. His cape falls 0.40 from the collar (from 0.57
# to 0.17); hers falls 0.45, to 0.12, the same width, teeth and curl at each share of its length. The lining under it
# goes with it. Nothing else differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/roseradef.py -- <the export's Roserade+f.glb> <out.glb>
# His cape and lining are left out by name and hers added in own(), roserade.py's own sheet with that one number
# changed.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, sheet, tri, smoothstep, args

CAPE, LINING = "#24703A", "#3A8E46"          # roserade.py's
FALL = 0.45                                  # his 0.40


def cape(inset, lift):
    def at(u, v):
        v = 0.015 + 0.97 * v
        c = 2 * u - 1
        z = 0.57 - FALL * v
        w = inset * (0.035 + 0.17 * np.sin(np.pi * np.clip(v, 0, 1) ** 1.1)) * (1 - v) ** 0.3
        w = w * (1 + 0.14 * tri(v * 7) * smoothstep(0.5, 0.7, v))
        x = c * w + 0.05 * v ** 3
        yb = 0.055 + 0.11 * np.sin(np.pi * np.clip(v / 1.1, 0, 1) ** 0.8)
        y = yb + lift - 1.6 * (c * w) ** 2
        return np.stack([x, y, z], -1)
    return at


def longer(k):
    k.add("cape", sheet(cape(1.0, 0.0), 16, 34, 0.012), CAPE, "cape", fuse=False)
    k.add("capein", sheet(cape(0.9, -0.007), 16, 34, 0.004), LINING, "cape", fuse=False)


variant("roserade", None, *args(), skip=("cape", "capein"), own=longer)
