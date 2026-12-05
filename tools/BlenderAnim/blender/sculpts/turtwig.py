# Turtwig sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/turtwig.py -- <the export's Turtwig.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, outward, polygon, srgb, inside, smoothstep, tri, unit, boxy, eye_look, args

src, out = args()
k = Kit(src, coat="scales")

HEAD, BODY, YELLOW, SHELL, BLACK, SOIL, TWIG, LEAF = \
    "#BEDB8E", "#B0D283", "#F3CB52", "#B07A4B", "#2D2A28", "#A9804F", "#8A5A33", "#4DB05A"
# The head is the design's largest part, seven tenths of the standing height: its crown just under the sprout's joint
# (0, -0.2, 0.8), its chin low before the front legs, its neck on the head's joint (0, -0.2, 0.36)
H = np.array([0, -0.29, 0.53])
SC, SR = np.array([0, 0.14, 0.335]), np.array([0.25, 0.285, 0.19])         # the shell: its middle and its radii
E = 0.003           # a painted edge under a voxel wide

# The body is a little wider than the shell below the shell's rim, so the shell is a dome that sits on it
k.add("body", ell((0, 0.14, 0.255), (0.26, 0.3, 0.165)), BODY, "body")
k.add("shell", ell(SC, SR), SHELL, "body", surface="shell")
k.add("head", ell(H, (0.285, 0.29, 0.26), deform=boxy(2.5)), HEAD, "head")
# The lower jaw: a lip just proud of the snout whose top meets the head along the mouth's line, its back end tilted
# up clear of the front legs
k.add("jaw", ell((0, -0.31, 0.366), (0.283, 0.25, 0.11), rot=(18, 0, 0), deform=boxy(2.5)), HEAD, "head")
k.add("tail", tube([(0, 0.4, 0.205), (0, 0.495, 0.19)], [0.045, 0.02]), BODY, "tail")
# The cheek's lobe behind the eye: a low dome on the side of the head
k.add("cheek", ell((0.19, -0.23, 0.44), (0.115, 0.15, 0.165)), HEAD, "head", mirror=True)
k.add("leg", tube([(0.17, -0.1, 0.2), (0.195, -0.12, 0.097)], [0.095, 0.1]), BODY, "leg{s}", mirror=True)
k.add("hind", tube([(0.17, 0.27, 0.2), (0.195, 0.29, 0.097)], [0.095, 0.1]), BODY, "hind{s}", mirror=True)

# The shell's black rim, a raised lip round its foot whose two ends are under the back of the head, and the band
# over its top from side to side: loose, so they keep their edges
def on_shell(d, lift):
    n = d / SR; n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return SC + d * SR + n * lift
def rim(u, v):
    th, ph = np.radians(-78 + 336 * u), np.radians(-14 + 20 * v)
    return on_shell(np.stack([np.cos(ph) * np.cos(th), np.cos(ph) * np.sin(th), np.sin(ph)], axis=-1), 0.005)
def band(u, v):
    y = (0.105 + 0.09 * v - SC[1]) / SR[1]
    a, s = np.radians(4 + 172 * u), np.sqrt(1 - y * y)
    return on_shell(np.stack([s * np.cos(a), y, s * np.sin(a)], axis=-1), 0.005)
k.add("rim", outward(sheet(rim, 97, 5, 0.014)), BLACK, "body", fuse=False, surface="shell")
k.add("band", outward(sheet(band, 41, 4, 0.012)), BLACK, "body", fuse=False, surface="shell")

k.add("twig", tube([(0, -0.25, 0.765), (0.004, -0.247, 0.82), (0, -0.242, 0.872)], [0.03, 0.022, 0.018]), TWIG, "leaves",
      fuse=False, surface="shell")
def leaf(V):
    V = V.copy()
    t = V[:, 0]
    w = np.where(t > 0, 1 - 0.85 * t ** 2, 1 - 0.5 * t ** 2)
    V[:, 1] *= w; V[:, 2] *= w
    return V
k.add("leaf", ell((0.113, -0.242, 0.9455), (0.145, 0.016, 0.08), rot=(0, -33, 0), deform=leaf), LEAF, "leaves",
      fuse=False, mirror=True, surface="leaf")

# The yellow of the lower jaw: under the mouth's line, which runs in the crease over the lip and rises along the
# cheek into the round lobe behind the eye
LOBE = np.array([0.3, -0.205, 0.44])
def yellow(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    line = 0.366 + 0.085 * smoothstep(-0.50, -0.20, y) - 0.2 * smoothstep(-0.20, -0.06, y)
    lobe = inside(np.hypot(y - LOBE[1], z - LOBE[2]) - 0.1, E) * inside(0.12 - x, E)
    return np.maximum(inside(z - line, E), lobe)
k.paint(yellow, YELLOW, on=["head", "jaw", "cheek"])
# The lobe's round edge and the beak's point, which dips over the lip in the middle of the front, are patches:
# paint's edge is a voxel soft where it crosses from one part onto another
k.decal(LOBE, (1, 0, 0), (0.108, 0.108), YELLOW, eps=0.003, rings=8, segs=48, mirror=True)
beak = polygon([(-1, 1), (1, 1), (0, -1)])
k.decal((0, -0.56, 0.36), unit(0, -1, 0.25), (0.14, 0.028), HEAD, eps=0.004, outline=lambda th: min(beak(th), 1.45),
        rings=6, segs=80)
# The shell is black under its rim and its band, so no brown shows at their edges
k.paint(lambda P: inside(P[:, 2] - 0.34, E), BLACK, on=["shell"])
k.paint(lambda P: inside(np.abs(P[:, 1] - 0.15) - 0.035, E), BLACK, on=["shell"])
# The patch of soil on the crown, seven points round it: a patch laid from above, so its zigzag is exact
star = polygon([(r * math.sin(a), -r * math.cos(a)) for i in range(14)
                for a, r in [(math.pi * i / 7, 1.0 if i % 2 == 0 else 0.7)]])
k.decal((0, H[1], 0.8), (0, 0, 1), (0.225, 0.225), SOIL, up=(0, 1, 0), eps=0.003, outline=lambda th: min(star(th), 1.0),
        rings=12, segs=84)
# Yellow toes, zigzag
def feet(P):
    cy = np.where(P[:, 1] < 0.08, -0.12, 0.29)
    th = np.arctan2(np.abs(P[:, 0]) - 0.195, P[:, 1] - cy)
    return inside(P[:, 2] - (0.07 + 0.03 * tri(th * 4 / (2 * math.pi))), E)
k.paint(feet, YELLOW, on=["leg", "hind"])

RING, DARK = srgb("#F0BE2E"), srgb("#14110F")
def eye(u, v):
    c = np.tile(RING, (len(u), 1))
    c[(u / 0.66) ** 2 + (v / 0.7) ** 2 < 1] = DARK
    return c
# The eyes sit on the head's front corners, a third of the way back along its side, as the design's do: seen from
# the front three-quarter the near one is whole and the far one all but hidden
de = unit(0.87, -0.49, -0.06)
EYE = (0.078, 0.102)
LID = srgb(HEAD)
def eyes(state):
    def look(u, v):
        c = eye_look(state, eye, LID, DARK)(u, v)
        c[(u / 0.66) ** 2 + (v / 0.7) ** 2 >= 1] = RING        # the ring stays, whatever the eye does
        return c
    k.decal(H + de * 0.28, de, EYE, look, eps=0.005, rings=20, segs=56, mirror=True)
    if state == "Open":
        # The open eye's highlight is a patch of its own, or its edge is a star's: up and toward the snout (the
        # fierce eye's lid lies over where it is)
        right = np.cross((0, 0, 1.0), de); right /= np.linalg.norm(right)
        up = np.cross(de, right)
        k.decal(H + de * 0.28 - right * 0.12 * EYE[0] + up * 0.36 * EYE[1], de, (0.2 * EYE[0], 0.27 * EYE[1]), "#FFFFFF",
                eps=0.008, rings=4, segs=24, mirror=True)
k.decal((0.04, -0.575, 0.52), unit(0.1, -1, 0.12), (0.011, 0.016), "#4A5A30", eps=0.004, rings=3, segs=12, mirror=True)

# A narrow band between the parts' colours: the shell's brown stays off the back of the head where the two meet
k.build(voxel=0.008, band=0.004)
k.eye_states(eyes)
k.export(out)
