# Piplup sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/piplup.py -- <the export's Piplup.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, lathe, on_ell, polygon, srgb, inside, smoothstep, unit, eye_look, args

src, out = args()
k = Kit(src, coat="scales")

LIGHT, BLUE, YELLOW, WHITE = "#9AD6F2", "#3A7FD8", "#F6C52B", "#F6FBFF"

# The joints of the export (head_local): body (0, 0, 0.28), head (0, 0, 0.46), wings (+-0.2, 0, 0.4), legs
# (+-0.1, -0.03, 0.1, on the root). A great round head on a small pear of a body, the head's blue coming down round
# the neck as a ruff and on down the back to the tail
H, HR = np.array([0, -0.01, 0.665]), (0.275, 0.26, 0.255)
B, BR = np.array([0, 0.01, 0.268]), (0.2, 0.188, 0.222)

def turn(rx, ry, rz):
    """A turn in degrees about x, then y, then z, as ell's rot: its matrix."""
    (ca, sa), (cb, sb), (cc, sc) = ((math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
    Y = np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])
    Z = np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
    return Z @ Y @ X

def pear(V):
    V = V.copy(); s = 1 - 0.1 * V[:, 2]
    V[:, 0] *= s; V[:, 1] *= s
    return V
k.add("body", ell(B, BR, deform=pear), LIGHT, "body")
k.add("head", ell(H, HR), BLUE, "head")

# The tail: three pointed feathers in a fan, up and back from low on the back, swept a little to the model's right so
# that both of the game's boards see it past the flipper
TAIL, ELEV, SWEEP = np.array([0, 0.16, 0.2]), 38, -20
def tail_feather(V):
    t = np.clip(V[:, 1], 0, 1)
    V = V.copy(); V[:, 0] *= 1 - 0.72 * t ** 1.3; V[:, 2] *= 1 - 0.4 * t
    return V
def feather(length, fan):
    V, F = ell((0, length / 2 - 0.035, 0), (0.052, length / 2, 0.032), deform=tail_feather)
    return V @ (turn(ELEV, 0, SWEEP) @ turn(0, 0, fan)).T + TAIL, F
# The rump the feathers stand in fills the creases where they meet the back
k.add("tailroot", ell(TAIL + (0.012, 0.03, 0.022), (0.072, 0.052, 0.056), rot=(ELEV, 0, SWEEP)), BLUE, "body")
k.add("tail", feather(0.29, 0), BLUE, "body")
k.add("tailout", feather(0.245, -34), BLUE, "body")
k.add("tailin", feather(0.245, 34), BLUE, "body")

# The flippers: long flat paddles that hang from the shoulders' joints under the ruff, narrow at the root
SHOULDER, FLIP, SPLAY, FACE = np.array([0.2, 0.0, 0.405]), 0.3, 16, -12
def paddle(V):
    V = V.copy()
    t = (1 - V[:, 2]) / 2                                   # 0 at the shoulder, 1 at the tip
    V[:, 1] *= 0.5 + 0.5 * smoothstep(0.0, 0.62, t)
    return V
FT = turn(0, -SPLAY, FACE)
V, F = ell((0, 0, 0), (0.03, 0.075, FLIP / 2), deform=paddle)
k.add("wing", (V @ FT.T + SHOULDER + FT @ np.array([0, 0, -FLIP / 2]), F), LIGHT, "wing{s}", fuse=False, mirror=True)

# The feet: a pad under a short ankle and three pointed toes fanned forward, turned out a little
ANKLE = np.array([0.1, -0.02, 0.0])
def toe_shape(V):
    t = np.clip(-V[:, 1], 0, 1)
    V = V.copy(); V[:, 0] *= 1 - 0.5 * t ** 1.5
    return V
k.add("ankle", ell(ANKLE + (0, 0.015, 0.06), (0.04, 0.045, 0.045)), YELLOW, "leg{s}", fuse=False, mirror=True, surface="shell")
k.add("pad", ell(ANKLE + (0, 0.01, 0.028), (0.052, 0.06, 0.028)), YELLOW, "leg{s}", fuse=False, mirror=True, surface="shell")
for name, a, L in (("toe", 8, 0.078), ("toeout", 34, 0.068), ("toein", -18, 0.068)):
    d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0])
    k.add(name, ell(ANKLE + d * 0.066 + (0, 0, 0.026), (0.033, L, 0.026), rot=(0, 0, a), deform=toe_shape), YELLOW,
          "leg{s}", fuse=False, mirror=True, surface="shell")

# The beak: short, broad and round, its tip turned down a little
def beak_shape(V):
    t = np.clip(-V[:, 1], 0, 1)
    V = V.copy(); s = 1 - 0.68 * t ** 1.4
    V[:, 0] *= s; V[:, 2] *= s
    V[:, 2] -= 0.25 * t ** 2
    return V
k.add("beak", ell((0, -0.258, 0.6), (0.066, 0.098, 0.05), deform=beak_shape), YELLOW, "head", fuse=False, surface="shell")

# The ruff: a short cape of the head's blue that hangs from under the head and stands out over the body, its hem in
# four round lobes (two on the chest, two behind) with a notch at the front. A loose piece, so its hem is crisp;
# its top is deep in the head, which turns on a bone of its own
RIM = 0.206
V, F = lathe((0, 0, 0.52), (0, 0, -1), [(0, 0.0), (0.1, 0.004), (0.155, 0.03), (0.183, 0.06), (0.198, 0.088), (RIM, 0.105),
                                        (0.2, 0.118), (0.186, 0.124), (0.166, 0.118), (0.12, 0.1), (0, 0.09)], seg=96)
th = np.arctan2(V[:, 0], -V[:, 1])
hem = smoothstep(0.55, 0.95, np.hypot(V[:, 0], V[:, 1]) / RIM)
lobes = np.abs(np.sin(2 * th)) ** 0.8
V[:, 2] -= np.where(V[:, 1] < 0, 0.055, 0.04) * lobes * hem
s = (1 + 0.03 * lobes * hem) * (1 - 0.07 * np.exp(-(th / 0.22) ** 2) * hem)
V[:, 0] *= s; V[:, 1] *= s * 0.93
V[:, 1] += 0.005
k.add("ruff", (V, F), BLUE, "body", fuse=False)
# Under the ruff the body's top is the same blue, and so is the cape: broad at the shoulders, narrowing down the
# back to the tail's root
k.paint(lambda P: inside(0.4 - P[:, 2]), BLUE, on=["body", "head"])
def cape(P):
    ph = np.abs(np.arctan2(P[:, 0], P[:, 1]))                # round the body from the middle of the back
    wide = 0.35 + 1.05 * smoothstep(0.12, 0.42, P[:, 2])
    return inside((ph - wide) * 0.18) * inside(0.075 - P[:, 2])
k.paint(cape, BLUE, on=["body", "tail"])

# The chest's two white ovals, high under the ruff's notch
SPOT, SN = on_ell(B, BR, (0.31, -1, 0.14))
k.decal(SPOT, SN, (0.037, 0.054), WHITE, eps=0.003, rings=8, segs=32, mirror=True)

# The face. Between the eyes the body's light blue comes up from the beak in a crown of three points; a white disc
# lies over each of its sides with the eye on it, and the white runs on under the beak
CROWN, CN = on_ell(H, HR, (0, -1, -0.25))
crown = polygon([(-0.6, -0.35), (0.6, -0.35), (1.0, 0.0), (1.0, 0.75), (0.64, 1.22), (0.31, 0.84), (0, 1.48),
                 (-0.31, 0.84), (-0.64, 1.22), (-1.0, 0.75), (-1.0, 0.0)])
k.decal(CROWN, CN, (0.085, 0.085), LIGHT, eps=0.003, outline=lambda t: min(crown(t), 2.0), rings=10, segs=144)
CHIN, CHN = on_ell(H, HR, (0, -1, -0.46))
k.decal(CHIN, CHN, (0.1, 0.052), WHITE, eps=0.004, rings=6, segs=40)
dd = unit(0.61, -0.79, -0.03)
DISC, DN = on_ell(H, HR, dd)
k.decal(DISC, DN, (0.108, 0.148), WHITE, eps=0.005, mirror=True)

# The eyes: tall ovals well apart, dark blue round a black pupil, a white light high in each. The open eye's light is
# a patch of its own over the pupil, so its edge is round; under the fierce eye's lid it is part of the eye's picture
NAVY, BLACK = srgb("#1F2F6B"), srgb("#0B0F1E")
EA, EB, LU, LV, LA, LB = 0.044, 0.074, 0.12, 0.5, 0.3, 0.26
def pupil(u, v):
    c = np.tile(NAVY, (len(u), 1))
    c[(u / 0.62) ** 2 + ((v + 0.05) / 0.72) ** 2 < 1] = BLACK
    return c
def eye(u, v):
    c = pupil(u, v)
    c[((u - LU) / LA) ** 2 + ((v - LV) / LB) ** 2 < 1] = (1, 1, 1)
    return c
EYE, EN = on_ell(H, HR, (0.47, -0.88, 0.02))
ER = np.cross((0, 0, 1.0), EN); ER /= np.linalg.norm(ER)
EU = np.cross(EN, ER)
LID = srgb(WHITE)
def eyes(state):
    if state != "Open":
        k.decal(EYE, EN, (EA, EB), eye_look(state, eye, LID, NAVY), eps=0.0075, rings=20, segs=56, mirror=True)
        return
    k.decal(EYE, EN, (EA, EB), pupil, eps=0.0075, rings=20, segs=56, mirror=True)
    k.decal(EYE + ER * LU * EA + EU * LV * EB, EN, (EA * LA, EB * LB), np.ones(3), eps=0.01, rings=5, segs=28, mirror=True)

k.build(voxel=0.007)
k.eye_states(eyes)
k.export(out)
