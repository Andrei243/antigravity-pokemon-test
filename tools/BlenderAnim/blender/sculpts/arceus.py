# Arceus (No. 493, its Normal look, no plate) sculpted again from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/arceus.py -- <the export's Arceus.glb> <out.glb>
# From its two pictures: a white creature reared on its hind legs. A round deep chest over a narrow waist, grey down the
# throat and the breast; an upright neck with two points behind it and one before; a small helmet of a head, grey under the
# brow, with a gold ridge down the nose, two tall ears and a great crest that sweeps back and up in an S, grey beneath; the
# forelegs lifted, long tapering shins that end in gold; a spur behind each hock; a tail like the crest; and about its waist
# a golden wheel of four forked arms, a green stone in each.
# The colours are the family's: arceusfighting.py's table swaps these very constants for each plate, so every part, paint
# and patch is given one of them plainly.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, torus, srgb, inside, smoothstep, unit, spline, eye_look, polygon, args, outward

WHITE, SHADE, GREY, GOLD, GOLD2, GEM = "#F0F0EC", "#C9CDD6", "#6E727C", "#E2BC48", "#CFA638", "#4CE07A"
EYE_GREEN, EYE_RED, INK = "#3EC070", "#D0303A", "#1E2A26"
J, HS = np.array([0, -0.135, 0.7]), 1.42                                               # the head is drawn about its root


TURN = math.radians(27)                                                               # the whole figure turned to its left, as the pictures have it


def turned(P, back=False):
    P = np.asarray(P, float); c, q = math.cos(TURN), math.sin(TURN) * (-1 if back else 1); return np.stack([P[..., 0] * c + P[..., 1] * q, -P[..., 0] * q + P[..., 1] * c, P[..., 2]], -1)


def grow(P):
    return J + (np.asarray(P, float) - J) * HS


def streamer(L, R, flat=0.6, sway=0.0, seg=26):
    """A long tapering lock in the middle plane: the line L with a radius a point, flattened sideways, its end swayed to +X."""
    L = np.array(L, float); V, F = tube(L, R, seg=seg, per=8); S = spline([tuple(p) for p in L], per=24); q = np.argmin(((V[:, None, 1:] - S[None, :, 1:]) ** 2).sum(2), 1) / (len(S) - 1); V[:, 0] = V[:, 0] * flat + sway * q ** 1.6; return outward((V, F))


def under(P, L, drop):
    """How far below the line L (by y) a point is, past drop: the grey beneath a lock."""
    S = spline([tuple(p) for p in np.array(L, float)], per=24); q = np.argmin(((P[:, None, 1:] - S[None, :, 1:]) ** 2).sum(2), 1); t = np.gradient(S[:, 1:], axis=0)[q]; n = np.stack([-t[:, 1], t[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None]; return ((P[:, 1:] - S[q][:, 1:]) * n).sum(1) + drop


def thorn(k, name, p, d, L, r, bone, colour=WHITE, flat=1.0, fuse=True, mirror=False, curl=(0, 0, 0), **kw):
    p, d, c = np.array(p, float), unit(*d), np.array(curl, float); V, F = tube([p - d * L * 0.25, p + d * L * 0.25, p + d * L * 0.65 + c * 0.35, p + d * L + c], [r, r * 0.85, r * 0.45, r * 0.06], seg=16, per=5); k.add(name, outward((V, F)), colour, bone, fuse=fuse, mirror=mirror, **kw)


CREST = grow([(0, -0.135, 0.762), (0, -0.085, 0.782), (0, -0.045, 0.822), (0, -0.018, 0.868), (0, 0.022, 0.9), (0, 0.075, 0.912), (0, 0.118, 0.914)])
TAIL = [(0, 0.17, 0.4), (0, 0.25, 0.425), (0, 0.315, 0.455), (0, 0.355, 0.5), (0, 0.405, 0.53), (0, 0.455, 0.535)]
NECK = [(0, -0.09, 0.48), (0, -0.118, 0.56), (0, -0.128, 0.64), (0, -0.13, 0.72)]


def add_body(k):
    A = lambda n, s, bone="body", **kw: k.add(n, s, WHITE, bone, **kw)
    A("chest", ell((0, -0.055, 0.43), (0.108, 0.118, 0.112), rot=(-20, 0, 0), sub=5)); A("waist", tube([(0, -0.02, 0.41), (0, 0.06, 0.385), (0, 0.13, 0.37)], [0.09, 0.076, 0.086], seg=28)); A("rump", ell((0, 0.135, 0.365), (0.094, 0.098, 0.088)))
    A("necklo", tube(NECK[:3], [0.078, 0.053, 0.044], seg=26)); A("neckhi", tube(NECK[2:], [0.044, 0.046], seg=26), "head")
    for i, (p, d, L, b) in enumerate((((0, -0.085, 0.64), (0, 1, 0.22), 0.13, "head"), ((0, -0.07, 0.56), (0, 1, 0.28), 0.13, "body"), ((0, -0.16, 0.6), (0, -1, 0.24), 0.085, "body"))):
        thorn(k, f"fin{i}", p, d, L, 0.039, b)
    # hind legs on the ground: a broad thigh, a hock with its spur, a long shin forward to a point
    A("thigh", tube([(0.07, 0.125, 0.36), (0.088, 0.15, 0.285), (0.092, 0.178, 0.215)], [0.076, 0.056, 0.036], seg=24), "hind{s}", mirror=True)
    A("shinH", tube([(0.092, 0.185, 0.215), (0.095, 0.16, 0.14), (0.098, 0.118, 0.058), (0.1, 0.09, 0.01)], [0.036, 0.034, 0.025, 0.008], seg=22), "hind{s}", mirror=True)
    thorn(k, "spurH", (0.092, 0.195, 0.2), (0.05, 0.8, 0.7), 0.12, 0.031, "hind{s}", mirror=True)
    # forelegs lifted, one higher than the other
    for s, t, kn, an, tip in ((1, "R", (0.105, -0.245, 0.405), (0.115, -0.285, 0.285), (0.12, -0.315, 0.165)), (-1, "L", (-0.108, -0.27, 0.345), (-0.112, -0.26, 0.23), (-0.112, -0.222, 0.115))):
        kn, an, tip = np.array(kn), np.array(an), np.array(tip); sh = np.array([0.075 * s, -0.09, 0.42]); A("arm" + t, tube([sh, (sh + kn) / 2 + (0, 0, 0.012), kn], [0.064, 0.05, 0.037], seg=24), "leg" + t); A("shin" + t, tube([kn, (kn + an) / 2 + (0, -0.006, 0), an, tip], [0.037, 0.038, 0.031, 0.008], seg=22), "leg" + t)
        thorn(k, "spur" + t, kn + (0, 0.012, -0.03), (0.1 * s, 1.0, -0.45), 0.09, 0.028, "leg" + t)


def add_hooves(k):
    """The gold blade up the front of each shin from its point."""
    for n, b, P, m in (("hoofH", "hind{s}", [(0.097, 0.129, 0.165), (0.0992, 0.093, 0.078), (0.1, 0.07, 0.002)], True), ("hoofR", "legR", [(0.1125, -0.292, 0.325), (0.118, -0.32, 0.222), (0.121, -0.328, 0.142)], False), ("hoofL", "legL", [(-0.1115, -0.296, 0.262), (-0.113, -0.264, 0.162), (-0.113, -0.222, 0.088)], False)):
        k.add(n, outward(tube(P, [0.003, 0.0215, 0.0045], seg=16, per=8)), GOLD, b, fuse=False, mirror=m, surface="metal")


def add_head(k):
    A = lambda n, s, **kw: k.add(n, s, WHITE, "head", **kw)
    A("cranium", ell(grow((0, -0.142, 0.74)), np.array((0.043, 0.056, 0.047)) * HS, sub=5)); A("muzzle", tube(grow([(0, -0.15, 0.742), (0, -0.195, 0.727), (0, -0.238, 0.698)]), np.array([0.042, 0.032, 0.012]) * HS, seg=24)); A("jaw", ell(grow((0, -0.16, 0.71)), np.array((0.031, 0.045, 0.024)) * HS, rot=(18, 0, 0)))
    V, F = streamer(CREST, np.array([0.042, 0.047, 0.043, 0.036, 0.026, 0.014, 0.002]) * HS, sway=0.03); k.add("crest", (V, F), WHITE, "head")
    for s in (1, -1):
        p, t = grow((0.026 * s, -0.152, 0.768)), grow((0.044 * s, -0.142, 0.85)); d = t - p; thorn(k, f"ear{s}", p, d, float(np.linalg.norm(d)), 0.0185 * HS, "head")
    n = grow([(0, -0.187, 0.7635), (0, -0.218, 0.744), (0, -0.244, 0.712), (0, -0.25, 0.682)]); V, F = tube(n, np.array([0.003, 0.0105, 0.011, 0.002]) * HS, seg=14, per=8); k.add("ridge", outward((V, F)), GOLD, "head", fuse=False, surface="metal")


WC, WN = np.array([0, 0.065, 0.385]), unit(0.14, 1, -0.24)
WA = unit(*np.cross((0, 0, 1.0), WN)); WA = WA if WA[0] > 0 else -WA; WB = unit(*np.cross(WN, WA)); WB = WB if WB[2] > 0 else -WB
WR = 0.2


def add_wheel(k):
    k.add("hoop", torus(WC, WN, WR, 0.0145, seg=88, rseg=12), GOLD, "body", fuse=False, surface="metal")
    for i, a in enumerate((47, 133, 227, 313)):
        a = math.radians(a); d = WA * math.cos(a) + WB * math.sin(a); w = -WA * math.sin(a) + WB * math.cos(a); s = 1 if i % 2 == 0 else -1; p = WC + d * WR
        k.add(f"arm{i}", outward(tube([p - d * 0.085 - w * s * 0.02, p - d * 0.03, p + d * 0.022, p + d * 0.075 + w * s * 0.008, p + d * 0.15 + w * s * 0.034], [0.003, 0.019, 0.027, 0.018, 0.002], seg=16, per=7)), GOLD, "body", fuse=False, surface="metal")
        k.add(f"prong{i}", outward(tube([p + d * 0.005, p + d * 0.045 - w * s * 0.028, p + d * 0.092 - w * s * 0.074], [0.017, 0.0145, 0.002], seg=14, per=7)), GOLD2, "body", fuse=False, surface="metal")
        V, F = ell((0, 0, 0), (0.0155, 0.029, 0.0285), sub=3); k.add(f"gem{i}", outward((p + d * 0.012 + V @ np.stack([w, d, WN]), F)), GEM, "body", fuse=False, surface="metal", glow=GEM)


def arceus(src, out):
    k = Kit(src, coat="skin"); add_body(k); add_head(k); add_hooves(k); add_wheel(k); k.add("tail", streamer(TAIL, [0.048, 0.046, 0.041, 0.034, 0.021, 0.002], flat=0.62, sway=0.05), WHITE, "tail")
    for part in k.parts:
        part["V"] = turned(part["V"])
    paint = k.paint; k.paint = lambda mask, colour, on=None: paint(lambda P: mask(turned(P, True)), colour, on=on)
    k.paint(lambda P: 0.55 * smoothstep(0.42, 0.3, P[:, 2]) * (P[:, 1] < 0.24), SHADE); k.paint(lambda P: 0.5 * smoothstep(0.03, 0.09, P[:, 1]) * (P[:, 2] > 0.5) * (P[:, 2] < 0.7), SHADE)
    # grey: the throat and breast into the belly, under the crest and the tail, the face under the brow, inside the shins
    def breast(P):
        w = np.interp(P[:, 2], [0.3, 0.36, 0.43, 0.5, 0.56, 0.62, 0.68], [0.05, 0.05, 0.047, 0.05, 0.03, 0.02, 0.018]); c = np.interp(P[:, 2], [0.3, 0.43, 0.56, 0.7], [-0.02, -0.055, -0.118, -0.13]); return inside(np.abs(P[:, 0]) - w, 0.004) * (P[:, 1] < c + 0.01) * inside(P[:, 2] - 0.69, 0.005)
    k.paint(breast, GREY, on=["chest", "neck", "waist"]); k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.045, 0.005) * inside(P[:, 2] - 0.335, 0.005) * (P[:, 1] < 0.12), GREY, on=["chest", "waist", "rump"])
    k.paint(lambda P: inside(under(P, CREST, 0.012 * HS), 0.004) * (P[:, 1] > J[1] + 0.02), GREY, on=["crest", "cranium"]); k.paint(lambda P: inside(under(P, TAIL, 0.012), 0.004) * (P[:, 1] > 0.2), GREY, on=["tail"])
    a, c = grow((0, -0.235, 0.714)), grow((0, -0.105, 0.752)); k.paint(lambda P: inside(P[:, 2] - np.interp(P[:, 1], [a[1], c[1]], [a[2], c[2]]), 0.0035) * inside(P[:, 1] - c[1], 0.006) * (P[:, 2] > 0.66), GREY, on=["cranium", "muzzle", "jaw"])
    k.build(voxel=0.0066, smooth=3, band=0.004, wband=0.035)
    CG, CR, CK, LID = srgb(EYE_GREEN), srgb(EYE_RED), srgb(INK), srgb(GREY); O = [(-1, -0.25), (-0.4, -0.75), (0.4, -0.7), (1, 0.1), (0.8, 0.62), (0.1, 0.5), (-0.6, 0.15)]; OUT = polygon(O)
    def eye(u, v):
        c = np.tile(CG, (len(u), 1)); c[np.hypot((u + 0.05) / 0.36, (v + 0.08) / 0.46) < 1] = CR; c[np.hypot((u + 0.05) / 0.15, (v + 0.08) / 0.2) < 1] = CK; f = np.array([math.hypot(a, b) / OUT(math.atan2(b, a)) for a, b in zip(u, v)]); c[f > 0.84] = CK; return c
    n = unit(0.82, -0.6, 0.0); E = grow((0.034, -0.18, 0.7275)); W = polygon([(-u, v) for u, v in O[::-1]])
    def lay(state):
        f = eye_look(state, eye, LID, CK, line=0.18)
        for m, o, look in (((1, 1, 1), OUT, f), ((-1, 1, 1), W, lambda u, v: f(-u, v))):
            k.decal(turned(E * m), turned(n * m), (0.03, 0.0245), look, eps=0.0055, rings=20, segs=56, outline=o, up=tuple(turned((0, 0.3, 1))))
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    arceus(*args())
