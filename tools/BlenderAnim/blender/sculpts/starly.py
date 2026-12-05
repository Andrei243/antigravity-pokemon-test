# Starly sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/starly.py -- <the export's Starly.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, lathe, axes, on_ell, polygon, outward, srgb, inside, smoothstep, tri, unit,
                       eye_look, args)

src, out = args()
k = Kit(src, coat="fur")

BODY, HEAD, COVERT, FLIGHT, WHITE, ORANGE, TIP = "#8F8286", "#4E4A4C", "#7F7377", "#494446", "#F4F4F2", "#F08A2C", "#3A3638"

# The joints of the export (head_local): body (0, 0, 0.28), head (0, -0.08, 0.40), wings (+-0.17, -0.02, 0.36),
# tail (0, 0.20, 0.28), legs (+-0.07, -0.02, 0.16, on the root). A plump body low over short legs, the head as wide
# as the body nearly and sunk into it, as the design has them
B, BR = np.array([0, 0.03, 0.265]), (0.235, 0.245, 0.2)
H, HR = np.array([0, -0.05, 0.505]), (0.215, 0.2, 0.185)

def turn(rx, ry, rz):
    """A turn in degrees about x, then y, then z, as ell's rot: its matrix."""
    (ca, sa), (cb, sb), (cc, sc) = ((math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
    Y = np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])
    Z = np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
    return Z @ Y @ X

k.add("body", ell(B, BR), BODY, "body")
k.add("head", ell(H, HR), HEAD, "head")
# The crease where the head sits on the body, filled by a part set back in it
k.add("neck", ell((0, -0.012, 0.385), (0.198, 0.212, 0.05)), HEAD, "body")
# The crest: a thick lock that rises from the crown and hooks forward
k.add("crest", tube([(0, 0.0, 0.65), (0, 0.02, 0.72), (0, -0.005, 0.765), (0, -0.055, 0.775), (0, -0.09, 0.75)],
                    [0.058, 0.046, 0.034, 0.021, 0.006]), HEAD, "head")

# A wing folded along the body's side from the shoulder's joint: a teardrop with three feather ends at its rear,
# its coverts a shade under the body's colour and its flight feathers dark below a zigzag
WC, WR, WT = np.array([0.212, 0.085, 0.285]), (0.036, 0.175, 0.105), turn(-14, -12, 10)
def folded(V):
    V = V.copy()
    t = np.clip(V[:, 1], 0, 1)
    ph = np.arctan2(V[:, 2], V[:, 1])                          # round the wing's own plane: 0 its rear, -90 below
    ends = 0.5 + 0.5 * np.cos(12 * (ph + math.radians(40)))
    ends = ends * smoothstep(math.radians(-100), math.radians(-80), ph) * (1 - smoothstep(math.radians(5), math.radians(25), ph))
    s = (1 - 0.35 * t) * (1 + 0.2 * ends)
    V[:, 2] *= s
    V[:, 1] *= 1 + 0.2 * ends
    V[:, 0] = np.sign(V[:, 0]) * np.abs(V[:, 0]) ** 0.6           # a blunt rim: a thin one frays in the remesh
    return V
V, F = ell((0, 0, 0), WR, deform=folded)
k.add("wing", (V @ WT.T + WC, F), COVERT, "wing{s}", mirror=True)
def flight(P):
    Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0])
    L = (Q - WC) @ WT
    return inside(L[:, 2] - (-0.03 + 0.4 * L[:, 1] + 0.02 * tri(L[:, 1] / 0.07)))
k.paint(flight, FLIGHT, on=["wing"])

# The tail: three feathers fanned up and back from the tail's joint, the white one between two dark ones and thicker
# than they are, so it shows on both faces
TAIL, TT = np.array([0, 0.2, 0.28]), 54
def feather(length, width, thick, fan):
    V, F = ell((0, length / 2, 0), (width, length / 2, thick))
    return outward((V @ (turn(TT, 0, 0) @ turn(0, 0, fan)).T + TAIL, F))
k.add("tailR", feather(0.3, 0.058, 0.015, -14), TIP, "tail", fuse=False)
k.add("tailL", feather(0.3, 0.058, 0.015, 14), TIP, "tail", fuse=False)
k.add("tailmid", feather(0.33, 0.044, 0.022, 0), WHITE, "tail", fuse=False)

# Short legs, their tops on the joints deep in the body, and three fat toes forward with one behind
ANKLE = np.array([0.085, -0.035, 0.03])
k.add("leg", tube([(0.07, -0.02, 0.16), ANKLE + (0, 0, 0.005)], [0.026, 0.021]), ORANGE, "leg{s}", fuse=False, mirror=True,
      surface="shell")
for name, tip in (("toe", (0.088, -0.135, 0.021)), ("toeout", (0.138, -0.115, 0.021)), ("toein", (0.04, -0.118, 0.021)),
                  ("spur", (0.09, 0.025, 0.02))):
    k.add(name, tube([ANKLE, tip], [0.023, 0.019]), ORANGE, "leg{s}", fuse=False, mirror=True, surface="shell")

# The beak: a stout cone a little wider than tall, its front half dark. Two loose pieces on one profile, the dark
# one a hair larger, so the line between them is crisp
BEAK, BD, BL, BCUT = np.array([0, -0.2, 0.478]), unit(0, -1, -0.12), 0.19, 0.105
def beak_r(s):
    return 0.07 * (1 - (s / BL) ** 1.6)
def beak(s0, s1, grow=1.0, n=10):
    ss = np.linspace(s0, s1, n)
    V, F = lathe(BEAK, BD, [(0, s0)] + [(beak_r(s) * grow, s) for s in ss if beak_r(s) > 1e-4] + [(0, s1)])
    a, b = axes(BD)
    V = V - np.outer((V - BEAK) @ b * 0.16, b)
    return V, F
k.add("beak", beak(0, BCUT + 0.002), ORANGE, "head", fuse=False, surface="shell")
k.add("beaktip", beak(BCUT - 0.003, BL, grow=1.035), TIP, "head", fuse=False, surface="shell")

# The dark ruff that hangs from the collar in ten points round the body, and under it the chest's white spot. The
# points are painted all round (their tops in the crease under the collar); the two of the front and the two by the
# tail are patches as well, laid over the spot, so their edges are crisp where they cross the white. The two by each
# wing stay paint: a patch there would land on the wing's shoulder
RZ, RA, POINTS = 0.323, 0.036, 10
def ruff(P):
    th = np.arctan2(P[:, 0], -P[:, 1])
    return inside(RZ + RA * tri(th * POINTS / (2 * math.pi) + 0.5) - P[:, 2])
k.paint(ruff, HEAD, on=["body"])
SPOT, SN = on_ell(B, BR, (0, -1, -0.065))
k.decal(SPOT, SN, (0.1, 0.098), WHITE, eps=0.003, rings=10, segs=48)
point = polygon([(-0.925, 0.85), (0.925, 0.85), (0, -1)])
up = (RZ - B[2]) / BR[2]
for i in (0, 4):
    th = math.radians((i + 0.5) * 360 / POINTS)
    c = math.sqrt(1 - up * up)
    at, n = on_ell(B, BR, (BR[0] * c * math.sin(th), -BR[1] * c * math.cos(th), BR[2] * up))
    k.decal(at, n, (0.07, 0.039), HEAD, eps=0.0055, outline=lambda t: min(point(t), 1.5), rings=6, segs=48, mirror=True)

# The white face: a wide lobe over each cheek, cut level where the ruff begins, the head's dark coming down between
# the two in a point to the beak's top
LOBE, LN = on_ell(H, HR, (0.6, -0.8, -0.14))
cut = polygon([(math.cos(t), max(math.sin(t), -0.69)) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)])
def cheek(th):
    return min(cut(th), 1.0)
k.decal(LOBE, LN, (0.117, 0.122), WHITE, eps=0.003, outline=cheek, rings=10, segs=72, mirror=True)
# Under the beak the lobes would meet in a white line that shows below it from the side: the chin is dark, as the
# ruff, a low round rise from the collar behind the beak's lower half
CHIN, CN = on_ell(H, HR, (0, -0.182, -0.077))
chin = polygon([(math.cos(t), -1 + 2 * math.sin(t)) for t in np.linspace(0, math.pi, 25)])
k.decal(CHIN, CN, (0.078, 0.031), HEAD, eps=0.005, outline=lambda t: min(chin(t), 1.5), rings=6, segs=48)

# The eyes: tall black ovals well apart, a white light in the middle of each. The open eye's light is a patch of its
# own over the black, so its edge is round; under the fierce eye's lid it is part of the eye's own picture
BLACK, LID = srgb("#141214"), srgb(WHITE)
EA, EB, LU, LV, LUP = 0.036, 0.056, 0.3, 0.36, 0.14
def eye(u, v):
    c = np.tile(BLACK, (len(u), 1))
    c[(u / LU) ** 2 + ((v - LUP) / LV) ** 2 < 1] = (1, 1, 1)
    return c
EYE, EN = on_ell(H, HR, (0.5, -0.85, 0.08))
side = np.cross((0, 0, 1.0), EN); side /= np.linalg.norm(side)
def eyes(state):
    if state != "Open":
        k.decal(EYE, EN, (EA, EB), eye_look(state, eye, LID, BLACK), eps=0.007, rings=20, segs=56, mirror=True)
        return
    k.decal(EYE, EN, (EA, EB), BLACK, eps=0.007, rings=20, segs=56, mirror=True)
    k.decal(EYE + np.cross(EN, side) * LUP * EB, EN, (EA * LU, EB * LV), np.ones(3), eps=0.0095, rings=5, segs=28,
            mirror=True)

k.build(voxel=0.006)
k.eye_states(eyes)
k.export(out)
