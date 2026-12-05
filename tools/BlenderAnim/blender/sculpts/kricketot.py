# Kricketot sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kricketot.py -- <the export's Kricketot.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, eye_look, polygon, on_ell, args

src, out = args()
k = Kit(src, coat="shell")

RED, BAND, CREAM, PLEAT, BROWN, GRAY = "#E2553A", "#8C3A24", "#F6E7AC", "#CDB273", "#A4482C", "#5E5E68"

# The export's joints: body (0, 0, 0.32), head (0, 0, 0.46), arms (+-0.17, -0.08, 0.3), legs (+-0.09, 0, 0.12),
# the antennae ("ears") (+-0.06, -0.02, 0.66)
BC, BR = np.array([0, 0, 0.33]), np.array([0.24, 0.22, 0.27])          # the body's egg
H, HR = np.array([0, -0.035, 0.535]), np.array([0.19, 0.17, 0.145])    # the head, a broad low dome

# A plump egg of a body, broadest low down, a dark band round its foot
def egg(V):
    V = V.copy()
    s = 1 + 0.06 * np.clip(-V[:, 2], 0, 1) - 0.1 * np.clip(V[:, 2], 0, 1) ** 2
    V[:, 0] *= s; V[:, 1] *= s
    return V
k.add("body", ell(BC, BR, deform=egg), RED, "body")
k.paint(lambda P: inside(P[:, 2] - 0.13, 0.004), BAND, on=["body"])
# The red face, which stands out of the collar's bowl; the shoulders round its foot are the bowl's cream floor
k.add("head", ell(H, HR), RED, "head")
k.paint(lambda P: inside(0.436 - P[:, 2], 0.004) * smoothstep(0.95, 1.2, np.arctan2(np.abs(P[:, 0]), -P[:, 1])),
        CREAM, on=["body"])

def skin(phi, z):
    """How far the body and the head reach from the upright axis at a height, along a bearing (0 the front)."""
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

# Short grey legs under it, round grey feet poking out in front, turned a little outward
k.add("leg", tube([(0.09, 0, 0.13), (0.1, -0.02, 0.05)], [0.05, 0.045]), GRAY, "leg{s}", mirror=True)
k.add("foot", ell((0.105, -0.05, 0.046), (0.072, 0.1, 0.046), rot=(0, 0, 14)), GRAY, "leg{s}", fuse=False, mirror=True)
# Stubby grey arms from the shoulders' joints, each one drop that swells to a round hand held at the edge of the
# cream front
k.add("arm", tube([(0.17, -0.08, 0.3), (0.17, -0.14, 0.272), (0.166, -0.183, 0.243), (0.164, -0.2, 0.228)],
                  [0.034, 0.043, 0.055, 0.05]), GRAY, "arm{s}", fuse=False, mirror=True)

# The cream front of the coat from the collar's points down to the dark band, pleated down its middle
k.decal((0, -0.22, 0.29), (0, -1, 0), (0.13, 0.16), CREAM, eps=0.003, rings=16, segs=64,
        outline=polygon([(-0.55, 1), (0.55, 1), (1, 0.45), (1, -0.85), (0.6, -1), (-0.6, -1), (-1, -0.85), (-1, 0.45)]))
for x in (-0.039, -0.013, 0.013, 0.039):
    k.decal((x, -0.22, 0.325), (0, -1, 0), (0.0045, 0.12), PLEAT, eps=0.005, rings=3, segs=24,
            outline=polygon([(-1, 1), (1, 1), (1, -1), (-1, -1)]))
# A darker seam down each side, where the coat's back meets its front
k.decal((0.22, -0.06, 0.27), unit(0.966, -0.26, 0), (0.005, 0.135), "#A8381F", eps=0.003, rings=2, segs=12, mirror=True)

# The great cream collar: a stiff bowl standing round the head from the neck, swelling to wide wings beside the face
# and to a rim level with the crown behind it, its rim turned in a little. In front it lies low under the cheeks and
# its two ends meet under the snout
ZB = 0.425
def collar(u, v):
    phi = 0.06 + u * (2 * math.pi - 0.12)                   # 0 is the front, pi the back
    f = np.minimum(phi, 2 * math.pi - phi)
    zt = 0.47 + 0.15 * smoothstep(0.75, 1.5, f) + 0.065 * smoothstep(1.3, 2.9, f)
    at = 0.215 + 0.062 * smoothstep(0.8, 1.5, f)
    bt = 0.2 + 0.09 * smoothstep(0.7, 2.5, f)
    rt = np.maximum(1 / np.sqrt((np.sin(phi) / at) ** 2 + (np.cos(phi) / bt) ** 2), skin(phi, zt) + 0.013)
    rb = skin(phi, ZB) + 0.006
    z = ZB + (zt - ZB) * v
    swell = np.sin(math.pi * v / 1.5)                       # widest three quarters of the way up
    r = np.maximum(rb + (rt - rb) * swell, skin(phi, z) + 0.006 + 0.007 * smoothstep(0, 0.3, v))
    return np.stack([r * np.sin(phi), -r * np.cos(phi), z], axis=-1)
k.add("collar", sheet(collar, 120, 24, 0.024), CREAM, "head", fuse=False, surface="shell")

# The collar's two points lying on the chest, from under the snout down and outward, each edged a shade darker.
# They are the body's, not the head's: the head turns, and would carry them through the chest. Each one's outer end
# rises under the collar's foot and sinks toward the body there, so nothing of it shows from behind
def lapel(drop, lift):
    def at(u, v):
        f = 1.3 * u
        tuck = smoothstep(0.9, 1.25, f)
        low = np.where(f < 0.5, 0.448 - 0.103 * f / 0.5, 0.345 + 0.1 * (f - 0.5) / 0.8) - drop * (1 - tuck)
        z = low + (0.462 - low) * v
        r = skin(f, z) + lift - (lift - 0.004) * tuck
        return np.stack([r * np.sin(f), -r * np.cos(f), z], axis=-1)
    return at
k.add("lapel", sheet(lapel(0, 0.014), 53, 8, 0.016), CREAM, "body", fuse=False, mirror=True, surface="shell")
k.add("lapeledge", sheet(lapel(0.009, 0.007), 53, 8, 0.01), PLEAT, "body", fuse=False, mirror=True, surface="shell")

# The brown snout and the brown spot on the crown
k.add("nose", ell((0, -0.225, 0.487), (0.07, 0.06, 0.05), rot=(-20, 0, 0)), BROWN, "head", fuse=False)
k.add("spot", ell((0, -0.095, 0.672), (0.07, 0.055, 0.028), rot=(-22, 0, 0)), BROWN, "head", fuse=False)

# The antennae: thick grey stalks leaning apart from the crown, each rolled up at its top into a tight scroll that
# curls over to the back, like a fern's head
def antenna():
    lean = math.radians(18)
    e1 = np.array([math.sin(lean), 0, math.cos(lean)])      # up the stalk's top
    e2 = np.array([0, 1.0, 0])                              # to the back
    pts = [np.array(p) for p in [(0.048, -0.03, 0.635), (0.09, -0.03, 0.695), (0.123, -0.03, 0.76)]]
    rad = [0.024, 0.03, 0.036]
    S, r0 = np.array([0.146, -0.03, 0.826]), 0.052          # where the scroll begins, and its first radius
    C = S + e2 * r0
    n = 18
    for i in range(n + 1):
        # the tube thins as it winds in, so the inner turn lies a step below the outer one, as a snail's shell
        t = i / n
        a = math.radians(450 * t)
        r = r0 - 0.04 * t
        pts.append(C + r * (-math.cos(a) * e2 + math.sin(a) * e1))
        rad.append(0.04 - 0.02 * t)
    return tube(pts, rad)
k.add("antenna", antenna(), GRAY, "ear{s}", fuse=False, mirror=True)

# Black upright eyes with a white glint, set wide apart just above the snout
BLACK, LID = srgb("#141214"), srgb(RED)
def eye(u, v):
    c = np.tile(BLACK, (len(u), 1))
    c[((u + 0.05) / 0.34) ** 2 + ((v - 0.32) / 0.32) ** 2 < 1] = (1, 1, 1)
    return c
EP, EN = on_ell(H, HR, (0.58, -0.78, 0.17))
def eyes(state):
    k.decal(EP, EN, (0.028, 0.04), eye_look(state, eye, LID, BLACK), eps=0.007, rings=20, segs=56, mirror=True)

k.build(voxel=0.007)
k.eye_states(eyes)
k.export(out)
