# Stunky sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stunky.py -- <the export's Stunky.glb> <out.glb>
# From its 3D picture, whose pixels the tail is traced in: a low heavy body on four stumps, a head as wide as it made of two
# great cheeks, with an owl's scowl on it, a cream cap that comes down in a V on an orange beak between two white eyes in
# orange, and two thick cream whiskers a side; and, larger than all of it, the tail: a plume that rises from the whole
# back in one sweep, cream along its front, and opens behind in eight broad purple blades. It stands in a plane that runs
# back and to the right, where both of the game's cameras see it broad. skuntank.py takes stump and pic_mask from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, inside, unit, spline, outward, args, sibling

lx = sibling("luxio"); lock, so, ex, cutout, lick = lx.lock, lx.so, lx.ex, lx.cutout, lx.lick
crumbs = sibling("ponyta").crumbs
PURPLE, CREAM, ORANGE, WHITE, CLAW = "#5E3064", "#F0DDA6", "#EE8E14", "#EEF0F2", "#DDDFE4"
INK, SEAM = "#17101A", "#33163A"

Q = 0.00183
T, N = unit(0.6, 0.8, 0), unit(0.8, -0.6, 0)


def tp(X, Y, d=0.0):
    """A pixel of the picture in the tail's own plane."""
    s = ((X - 206) * Q - 0.0522) / 0.929
    return np.array([0, 0.1, 0]) + T * s + N * d + np.array([0, 0, (500 - Y) * Q - 0.12 * s])


def tail_px(P):
    s = (P - (0, 0.1, 0)) @ T; return (s * 0.929 + 0.0522) / Q + 206, 500 - (P[:, 2] + 0.12 * s) / Q


def stump(b, tag, bone, at, root, mass, r, colour, claws=0.03, paw=1.0):
    """A short thick leg to each side's own place, three pale claws at its front."""
    b.each(tag + "mass", lambda s: ell(*mass(s)), colour, bone)
    b.each(tag, lambda s: tube([root(s), np.array(at[s]) + (0, 0.012, (root(s)[2]) * 0.5), np.array(at[s]) + (0, 0, r[2] * 0.93)], r, seg=18), colour, bone)
    b.each(tag + "foot", lambda s: ell(np.array(at[s]) + (0, -0.014, r[2] * 0.52 * paw), (r[2] * 1.04 * paw, r[2] * 1.2 * paw, r[2] * 0.54 * paw)), colour, bone)
    for i in range(3):
        q = i - 1; d = unit(q * 0.4, -1, 0)
        def claw(s, q=q, d=d):
            p = np.array(at[s]) + (q * r[2] * 0.6 * paw, -0.014 - r[2] * (1.0 - 0.18 * q * q) * paw, r[2] * 0.42 * paw); L = claws
            return lick([p - d * L * 0.4, p + d * L * 0.2 + (0, 0, L * 0.06), p + d * L * 0.65 - (0, 0, L * 0.1), p + d * L * 0.95 - (0, 0, min(L * 0.5, p[2] - 0.002))], np.array([0.36, 0.38, 0.25, 0.03]) * L, (0, 0.2, 1), 0.85)
        b.each(f"{tag}claw{i}", claw, CLAW, bone, fuse=False, surface="shell")


# ---- Stunky -------------------------------------------------------------------------------------------------------------------
FORE = {"R": (0.075, -0.125, 0), "L": (0.075, -0.06, 0)}
HIND = {"R": (0.078, 0.205, 0), "L": (0.078, 0.125, 0)}
H, HR, R = np.array([0, -0.185, 0.252]), np.array([0.118, 0.105, 0.108]), 0.12


def add_body(b):
    b.add("chest", ell((0, -0.06, 0.235), (0.108, 0.125, 0.11)), PURPLE, "body")
    b.add("middle", ell((0, 0.06, 0.25), (0.112, 0.16, 0.122)), PURPLE, "body")
    b.add("rump", ell((0, 0.14, 0.24), (0.113, 0.115, 0.12)), PURPLE, "body")
    stump(b, "fore", "leg{s}", FORE, lambda s: np.array((0.068, -0.075, 0.17)), lambda s: ((0.066, -0.075, 0.19), (0.054, 0.062, 0.08)), [0.054, 0.05, 0.045], PURPLE)
    stump(b, "hind", "hind{s}", HIND, lambda s: np.array((0.068, 0.15, 0.18)), lambda s: ((0.064, 0.15, 0.2), (0.06, 0.08, 0.1)), [0.06, 0.052, 0.045], PURPLE)
    b.paint(lambda P: inside(P[:, 2] - 0.14, 0.003) * inside(np.abs(P[:, 0]) - 0.06, 0.004), CREAM, on=["chest", "middle", "rump"])
    b.paint(lambda P: inside(0.312 - P[:, 2] + 0.12 * (P[:, 1] + 0.1), 0.003), CREAM, on=["chest", "middle", "rump"])


def add_tail(b):
    b.add("plume", tube([tp(215, 345), tp(262, 300), tp(296, 245), tp(326, 190), tp(352, 145)], np.array([20, 50, 62, 56, 22]) * Q, seg=20), PURPLE, "tail")
    for p in b.k.parts[-1:]:
        V = p["V"]; p["V"] = V - np.outer(((V - (0, 0.1, 0)) @ N) * 0.42, N)
    L = [((322, 165), (372, 122), (421, 107), 21), ((335, 190), (398, 154), (453, 140), 24), ((345, 218), (412, 194), (477, 190), 25), ((345, 246), (424, 238), (478, 286), 26), ((340, 270), (410, 274), (467, 332), 25),
         ((330, 292), (383, 308), (421, 349), 20), ((322, 306), (374, 334), (426, 385), 20), ((310, 318), (342, 346), (370, 372), 17)]
    for i, (p, m, q, w) in enumerate(L):
        d = 0.012 * (-1) ** i
        lock(b, f"blade{i}", [tp(*p), tp((p[0] + m[0]) / 2, (p[1] + m[1]) / 2, d), tp(*m, d), tp((m[0] + q[0]) / 2 + 4, (m[1] + q[1]) / 2 - 4, d * 0.6), tp(*q)], np.array([w * 0.8, w, w * 0.92, w * 0.52, 2.2]) * Q, N, PURPLE, "tail", f=0.5)
    pale = [(150, 370), (205, 270), (236, 240), (258, 190), (292, 138), (352, 90), (334, 122), (312, 162), (301, 190), (298, 243), (331, 225), (320, 249), (304, 263), (333, 268), (298, 283), (302, 292), (282, 296), (225, 322)]
    b.paint(lambda P: lx.poly_mask(*tail_px(P), pale, edge=2.2), CREAM)
    crumbs(b.k.build(voxel=0.0068, smooth=3, name="tail", wband=0.05))


def add_head(b):
    b.look((0, -0.12, 0.25), yaw=16)
    b.add("head", ell(H, HR), PURPLE, "head")
    b.add("cheek", ell(H + (0.056, -0.045, -0.032), (0.076, 0.078, 0.08)), PURPLE, "head", mirror=True)
    b.add("beak", ell(H + (0, -0.095, 0.01), (0.03, 0.03, 0.035)), CREAM, "head")
    lock(b, "ear", [H + (0.07, 0.0, 0.055), H + (0.086, 0.0, 0.11), H + (0.09, 0.004, 0.168)], [0.048, 0.03, 0.004], (0.4, 1, 0), CREAM, "head", f=0.55, mirror=True)
    cap = lx.mirrored([(0.0, 0.234), (0.018, 0.262), (0.05, 0.296), (0.088, 0.322), (0.12, 0.335), (0.17, 0.335), (0.2, 0.5), (0.0, 0.6)])
    b.paint(lambda P: lx.poly_mask(np.arctan2(P[:, 0], -(P[:, 1] - H[1])) * R, P[:, 2], cap) * inside(P[:, 1] - H[1] - 0.0, 0.004), CREAM, on=["head", "cheek", "beak"])
    b.paint(lambda P: inside(P[:, 1] - H[1] - 0.004, 0.003) * -1 + inside(0.318 - P[:, 2], 0.003), CREAM, on=["head"])
    b.paint(lambda P: inside(0.074 + 0.16 * np.clip(P[:, 2] - 0.32, 0, 1) - np.abs(P[:, 0]), 0.0025) * inside(H[1] + 0.004 - P[:, 1], 0.003), PURPLE, on=["ear"])
    for s, d in ((1, "R"), (-1, "L")):                                          # the ears' orange, on their outer side
        lock(b, "earin" + d, [H + ((0.098) * s, 0.012, 0.062), H + (0.104 * s, 0.011, 0.1), H + (0.0985 * s, 0.009, 0.14)], [0.017, 0.0165, 0.002], (1, 0.35 * s, 0), ORANGE, "head", f=0.5, fuse=False, seg=10, surface="skin")
        for i, (o, z) in enumerate(((0.105, 0.012), (0.066, -0.028))):
            p = H + (0.112 * s, -0.062, -0.03); q = p + np.array([o * s, -0.018, z]); lock(b, f"whisker{d}{i}", [p, p * 0.6 + q * 0.4 + (0, -0.004, 0.002), q], [0.0115, 0.0135, 0.002], (0, 1, 0), CREAM, "head", f=0.8, fuse=False, seg=10)
    lock(b, "nape", [H + (0.02, 0.08, 0.075), H + (0.03, 0.11, 0.115), H + (0.034, 0.115, 0.15), H + (0.033, 0.1, 0.192)], [0.038, 0.034, 0.021, 0.002], (1, 0, 0), CREAM, "head", f=0.6, fuse=False)
    b.ahead()


EYE = (H + (0.05, -0.105, 0.022), unit(0.5, -0.86, 0.1), (0.031, 0.034))
EYEO = [(-1.05, -0.62), (-0.35, 0.16), (0.35, 0.75), (0.95, 1.12), (1.12, 0.35), (0.92, -0.42), (0.4, -0.88), (-0.3, -0.98), (-0.8, -0.86)]


def add_face(b, tree):
    p, n, (w, h) = EYE
    for s in (1, -1):
        f = so.Face(tree, p, n, s); O = [(-1.25, -0.72), (-0.35, 0.28), (0.4, 0.92), (1.2, 1.45), (1.62, 0.6), (1.42, -0.5), (0.75, -1.25), (-0.3, -1.38), (-1.0, -1.12)]
        b.add(f"rim{s}", cutout(f.at, [(u * w, v * h) for u, v in spline([(*q, 0) for q in O], per=3, closed=True)[:, :2]], 0.004, 0.008, 0.012), ORANGE, "head", fuse=False, surface="skin")
    b.add("nose", tube([H + (0, -0.128, 0.022), H + (0, -0.138, -0.004), H + (0, -0.13, -0.03)], [0.0095, 0.0125, 0.003], seg=12), ORANGE, "head", fuse=False, surface="shell")
    f = so.Face(tree, H + (0, -0.12, -0.066), (0, -1, 0)); b.add("seam", cutout(f.at, so.stroke([(0, 0.034), (0, 0.0), (0, -0.036)], 0.006), 0.002, 0.01, 0.01), SEAM, "head", fuse=False, surface="skin")


def add_eyes(b, tree):
    p, n, half = EYE
    ex.eyes_of(b, tree, p, n, half, EYEO, [(None, WHITE, None), (so.oval(0.17, 0.36, (-0.12, -0.12)), INK, None)], INK, brow=(-0.02, 0.85), rim=1.07, line=0.26, fine=0.013, base=0.006)


def stunky(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k)
    add_body(b); add_head(b)
    b.again(); tree = b.skin(0.0068); add_face(b, tree); b.ahead()
    b.build(voxel=0.0068, smooth=5, band=0.004, wband=0.045)
    add_tail(b)
    b.again(); add_eyes(b, tree); b.ahead()
    k.export(out)


if __name__ == "__main__":
    stunky(*args())
