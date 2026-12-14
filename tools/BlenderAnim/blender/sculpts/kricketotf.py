# The female Kricketot: the male's script (kricketot.py, untouched) through the kit's variant(), with a bigger cream
# collar: its wings beside the face rise higher and stand further out. His collar's rim rises 0.15 from the front to the
# wings and 0.065 more to the back, and the wings swell 0.062 out past the front's half width; on her they rise 0.18
# and 0.08 and swell 0.078, so the collar's top stands some 0.03 higher and each wing some 0.016 wider, as her picture
# has it beside his. Its foot, its front under the snout and everything else are his. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/kricketotf.py -- <the export's Kricketot+f.glb> <out.glb>
# His collar is left out by name and hers added in own(), the same sheet with those three numbers changed; the shape
# of the body and head it hugs (skin) is copied from kricketot.py as it stands, which must change with it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, sheet, smoothstep, args

CREAM = "#F6E7AC"
BC, BR = np.array([0, 0, 0.33]), np.array([0.24, 0.22, 0.27])          # kricketot.py's body
H, HR = np.array([0, -0.035, 0.535]), np.array([0.19, 0.17, 0.145])    # and head
ZB = 0.425
RISE, BACK, WING = 0.18, 0.08, 0.078                                    # his 0.15, 0.065, 0.062


def skin(phi, z):
    """kricketot.py's skin: how far the body and the head reach from the upright axis at a height, along a bearing."""
    s, c = np.sin(phi), np.cos(phi)
    zn = (z - BC[2]) / BR[2]
    g = np.sqrt(np.clip(1 - zn ** 2, 0, 1)) * (1 + 0.06 * np.clip(-zn, 0, 1) - 0.1 * np.clip(zn, 0, 1) ** 2)
    body = g / np.sqrt((s / BR[0]) ** 2 + (c / BR[1]) ** 2)
    hs = np.sqrt(np.clip(1 - ((z - H[2]) / HR[2]) ** 2, 1e-6, 1))
    a, b = HR[0] * hs, HR[1] * hs
    A = (s / a) ** 2 + (c / b) ** 2
    B = 2 * c * H[1] / b ** 2
    C = (H[1] / b) ** 2 - 1
    disc = B * B - 4 * A * C
    head = np.where(disc > 0, (-B + np.sqrt(np.clip(disc, 0, None))) / (2 * A), 0)
    return np.maximum(body, head)


def collar(u, v):
    phi = 0.06 + u * (2 * math.pi - 0.12)
    f = np.minimum(phi, 2 * math.pi - phi)
    zt = 0.47 + RISE * smoothstep(0.75, 1.5, f) + BACK * smoothstep(1.3, 2.9, f)
    at = 0.215 + WING * smoothstep(0.8, 1.5, f)
    bt = 0.2 + 0.09 * smoothstep(0.7, 2.5, f)
    rt = np.maximum(1 / np.sqrt((np.sin(phi) / at) ** 2 + (np.cos(phi) / bt) ** 2), skin(phi, zt) + 0.013)
    rb = skin(phi, ZB) + 0.006
    z = ZB + (zt - ZB) * v
    swell = np.sin(math.pi * v / 1.5)
    r = np.maximum(rb + (rt - rb) * swell, skin(phi, z) + 0.006 + 0.007 * smoothstep(0, 0.3, v))
    return np.stack([r * np.sin(phi), -r * np.cos(phi), z], axis=-1)


def bigger(k):
    k.add("collar", sheet(collar, 120, 24, 0.024), CREAM, "head", fuse=False, surface="shell")


variant("kricketot", None, *args(), skip=("collar",), own=bigger)
