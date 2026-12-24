# Gyarados sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gyarados.py -- <the export's Gyarados.glb> <out.glb>
#
# From the references: a sea serpent that is half head. The head is a great blue skull with its mouth thrown open, taller
# than the skull itself and rimmed with a yellow lip, dark within, a broad tongue and four fangs; a crest of three deep
# blue horns that spring from one root between the eyes, the outer two lying over them as a scowl; white fins with a blue
# spine for ears and lobes behind the cheeks; two blue barbels that hang and hook. Behind it a body as thick as a barrel,
# in rings, yellow down its belly and blue down its back with a yellow spot on each ring, white thorny fins along its
# ridge, and a tail that rises in an arch and ends in a fan of three blue rays.
# The body is traced in the 3D picture's own pixels as the game's front camera sees them (px: a pixel and how far behind
# the middle it lies), the tail drawn up a little so that the belly rests near the ground; the head is written straight
# ahead and turned toward -X (Swim), so that the mouth is seen half from the side. Weights go by the distance along it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, loop, srgb, inside, smoothstep, unit, spline, outward, sibling, args

fi = sibling("finneon")
Swim, Bird, Vane, pad, ramp, cutout, eyes_of, so = fi.Swim, fi.Bird, fi.Vane, fi.pad, fi.ramp, fi.cutout, fi.eyes_of, fi.so

BLUE, BLUE2, BLUE3, NAVY, NAVY2, NAVY3 = "#1C9FDE", "#3CC0F6", "#1579B4", "#1E5FA6", "#2F7FCB", "#143F76"
YELLOW, YELLOW2, YELLOW3, GROOVE = "#DCCB74", "#EEE29A", "#B9A858", "#9C8B45"
WHITE, WHITE2, MAW, MAW2, TONGUE, TONGUE2, LIP, TOOTH, INK = "#C6CED4", "#DDE3E7", "#5E1820", "#8A2A30", "#D9635F", "#EE837C", "#E3D280", "#EDEFEA", "#14141C"
E, N, UP = np.array([0.853, 0.522, 0.0]), np.array([-0.522, 0.853, 0.0]), np.array([0, 0, 1.0])
S, X0, Y0 = 0.0025, 190, 440


def px(X, Y, away=0.0):
    return E * (X - X0) * S + N * away + UP * (Y0 - Y) * S


# the body's middle from the tail's root to the nape: pixels, half its thickness, how far away; which way its belly looks (right, away, up); how wide the yellow is
ROWS = [(407, 352, 11, 0.13, (-1, -0.25, 0.1), 0.3), (419, 330, 16, 0.13, (-1, -0.25, 0.0), 0.3), (422, 304, 19.5, 0.13, (-1, -0.25, -0.2), 0.35), (408, 281, 22.5, 0.13, (-0.6, -0.25, -0.8), 0.4), (380, 274, 26, 0.125, (0.05, -0.25, -1), 0.42), (349, 288, 30, 0.115, (0.5, -0.25, -0.85), 0.45),
        (322, 316, 34.5, 0.095, (0.55, -0.25, -0.8), 0.45), (295, 348, 39.5, 0.065, (0.4, -0.35, -0.8), 0.4), (262, 370, 46, 0.025, (0.1, -0.55, -0.8), 0.25), (232, 358, 51, -0.01, (-0.35, -0.75, -0.45), 0.24), (222, 318, 50, -0.03, (-0.5, -0.85, -0.05), 0.38), (225, 272, 49, -0.04, (-0.52, -0.85, 0), 0.4),
        (232, 226, 48, -0.045, (-0.52, -0.85, 0), 0.4), (238, 182, 44.5, -0.045, (-0.6, -0.8, -0.1), 0.4), (231, 146, 41, -0.045, (-0.7, -0.6, -0.5), 0.3), (201, 127, 40, -0.045, (-0.3, -0.5, -1), 0.3), (166, 128, 41, -0.05, (0, -0.4, -1), 0.3)]
_p = spline([px(*r[:2], r[3]) for r in ROWS], per=10); _k = np.arange(len(_p)) / 10; _s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_p, axis=0), axis=1))]); LONG = _s[-1]; M = 440
LINE = spline([px(*r[:2], r[3]) for r in ROWS], n=M); KEY = np.interp(np.linspace(0, LONG, M), _s, _k); I = np.arange(len(ROWS))
RAD = np.interp(KEY, I, [r[2] * S for r in ROWS]); BEL = np.stack([np.interp(KEY, I, q) for q in np.array([E * r[4][0] + N * r[4][1] + UP * r[4][2] for r in ROWS]).T], 1); WIDE = np.interp(KEY, I, [r[5] for r in ROWS])
T = np.gradient(LINE, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); BEL = BEL - T * (BEL * T).sum(1, keepdims=True); BEL /= np.linalg.norm(BEL, axis=1, keepdims=True); SIDE = np.cross(T, BEL)
RINGS = np.concatenate([[0], np.cumsum(LONG / (M - 1) / (1.06 * (RAD[1:] + RAD[:-1]) / 2))])                              # how many rings along it is


def along(P):
    P = np.asarray(P, float)
    return np.concatenate([((q[:, None] - LINE[None]) ** 2).sum(2).argmin(1) for q in np.array_split(P, max(len(P) // 3000, 1))])


def add_body(b):
    # each ring swells between the grooves
    f = RINGS % 1; r = RAD * (0.885 + 0.145 * np.sin(math.pi * np.clip(f, 0, 1)) ** 0.55); w = np.arange(0, M, 3)
    b.add("body", tube(LINE[w], r[w], seg=30, per=1), BLUE, "body")
    def place(P):
        """Its sample, how far through its ring, and the angle from the middle of its belly (degrees)."""
        j = along(P); d = P - LINE[j]; s = (d * T[j]).sum(1) / (1.06 * RAD[j]); return j, (RINGS[j] + s) % 1, np.degrees(np.abs(np.arctan2((d * SIDE[j]).sum(1), (d * BEL[j]).sum(1))))
    own = lambda P, j: np.linalg.norm(P - LINE[j], axis=1) < RAD[j] * 1.2                              # the head's skin is no part of it
    half = lambda j: np.degrees(np.arccos(WIDE[j]))
    def belly(P):
        j, f, a = place(P); return inside((a - half(j) - 9 * np.abs(f - 0.5) + 3) * RAD[j] * 0.0175, 0.0045) * (KEY[j] < 14.2) * own(P, j)
    def spots(P):
        j, f, a = place(P); m = half(j) + np.interp(KEY[j], [0, 7, 10, 14], [34, 34, 26, 26]); return inside((np.hypot((f - 0.5) / 0.3, (a - m) / np.interp(KEY[j], [7, 11], [15, 12])) - 1) * RAD[j] * 0.25, 0.004) * (KEY[j] > 0.5) * (KEY[j] < 13.6) * own(P, j)
    lit = lambda P: (lambda j: ((P - LINE[j]) @ unit(0.1, -0.55, 0.8)) / RAD[j])(along(P))
    b.paint(lambda P: 0.75 * smoothstep(0.2, 0.9, lit(P)), BLUE2); b.paint(lambda P: 0.75 * smoothstep(-0.2, -0.9, lit(P)), BLUE3)
    yellow = lambda P: np.maximum(belly(P), spots(P))
    b.paint(yellow, YELLOW); b.paint(lambda P: 0.8 * yellow(P) * smoothstep(0.1, 0.75, lit(P)), YELLOW2); b.paint(lambda P: 0.65 * yellow(P) * smoothstep(-0.45, -1.0, lit(P)), YELLOW3)
    def groove(P):
        j, f, a = place(P); return inside(np.minimum(f, 1 - f) * 1.06 * RAD[j] - 0.0048, 0.004) * (KEY[j] < 14.4)
    b.paint(lambda P: 0.75 * groove(P) * belly(P), GROOVE); b.paint(lambda P: 0.7 * groove(P) * (1 - belly(P)), BLUE3)


# ==== the head: x to its side, y ahead is below nought, z up, from the skull's middle ==============================================
HC = px(133, 141, -0.055)
RIM = [(0, 0.182, -0.1), (0.05, 0.18, -0.101), (0.079, 0.166, -0.11), (0.096, 0.135, -0.16), (0.108, 0.1, -0.225), (0.093, 0.112, -0.29), (0.07, 0.135, -0.347), (0.04, 0.152, -0.362), (0, 0.158, -0.364)]
RIM = np.array([(x, -d, z) for x, d, z in RIM] + [(-x, -d, z) for x, d, z in RIM[-2:0:-1]])
AT = np.linspace(0, 2 * math.pi, 48, endpoint=False); MID = np.array([0, 0, -0.225])


def ring_of(P):
    """A closed run of points told again by the angle about the mouth's middle, seen from ahead."""
    q = spline(P, per=12, closed=True); a = np.arctan2(q[:, 2] - MID[2], q[:, 0]) % (2 * math.pi); o = np.argsort(a); return np.stack([np.interp(AT, a[o], q[o, c], period=2 * math.pi) for c in range(3)], 1)


class Head(Swim):
    """The head's frame with its middle at nought, for what is mirrored about it (the eyes)."""

    def out(self, V):
        return super().out(V) + HC


def hoop(y, z, w, up, down, p=2.3):
    c, s = (np.sign(q) * np.abs(q) ** (2 / p) for q in (np.cos(AT), np.sin(AT))); return np.stack([w * c, np.full(len(AT), y), z + np.where(s > 0, up, down) * s], 1)


def add_head(b):
    o = HC; put = lambda x, d, z: o + np.array([x, -d, z]); L = ring_of(RIM)
    inner = [L * (0.97, 1, 1) + (MID * (0, 0, 1) - L * (0, 0, 1)) * 0.03, hoop(-0.075, -0.222, 0.082, 0.095, 0.095), hoop(-0.04, -0.195, 0.056, 0.06, 0.055), hoop(-0.012, -0.178, 0.018, 0.02, 0.02)]
    outer = [L + (L - MID) * (0.05, 0, 0.05) + (0, 0.012, 0), L * (1.07, 0, 1.06) + (0, 0, 0.0135) + np.stack([0 * AT, L[:, 1] * 0.62, 0 * AT], 1), hoop(-0.03, -0.14, 0.118, 0.12, 0.168), hoop(0.03, -0.09, 0.115, 0.13, 0.115), hoop(0.075, -0.05, 0.08, 0.1, 0.09)]
    R = inner[::-1] + [L] + outer; n = len(AT); V = np.vstack(R); F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(R) - 1) for j in range(n)] + [list(range(n))[::-1], [(len(R) - 1) * n + j for j in range(n)]]
    b.add("jaws", outward((V + o, F)), BLUE, "head")
    b.add("skull", ell(put(0, -0.005, 0.005), (0.122, 0.13, 0.122)), BLUE, "head"); b.add("snout", tube([put(0, 0.06, -0.03), put(0, 0.12, -0.055), put(0, 0.163, -0.075)], [0.095, 0.066, 0.036], seg=22), BLUE, "head")
    b.add("nostril", ell(put(0.03, 0.168, -0.066), (0.027, 0.028, 0.022)), BLUE, "head"); b.add("nostrill", ell(put(-0.03, 0.168, -0.066), (0.027, 0.028, 0.022)), BLUE, "head")
    for i, (p, q, w) in enumerate((((0.07, -0.045, 0.05), (0.152, -0.17, 0.062), 0.036), ((0.08, -0.045, 0.0), (0.165, -0.14, 0.0), 0.036), ((0.08, -0.01, -0.095), (0.142, -0.095, -0.118), 0.042))):      # the lobes behind the brow and the cheek
        for s in (1, -1):
            b.add(f"lobe{i}{s}", pad(put(p[0] * s, *p[1:]), put(q[0] * s, *q[1:]), w, 0.022, (0.8 * s, -0.5, 0.25), most=0.4)[0], BLUE, "head")
    # what lies nearer the bowl of the mouth than the skin of the jaws is dark
    def tree(rings, pull):
        P = np.vstack([a + (c - a) * t for a, c in zip(rings, rings[1:]) for t in (0, 0.25, 0.5, 0.75)] + [rings[-1]]); kd = KDTree(len(P))
        for i, p in enumerate(P):
            kd.insert(p, i)
        kd.balance(); return kd
    a, c = tree(inner[0:], 0), tree([L + (0, 0.001, 0)] + outer, 0)
    def dark(P):
        q = P - o; m = np.zeros(len(P)); z = np.nonzero((np.abs(q[:, 0]) < 0.11) & (q[:, 1] < 0.03) & (q[:, 1] > -0.19) & (q[:, 2] < -0.095) & (q[:, 2] > -0.37))[0]
        m[z] = [inside(np.array(a.find(p)[2] - c.find(p)[2]), 0.003) for p in q[z]]; return m
    lit = lambda P: (P - o) @ unit(0.15, -0.45, 0.8); near = lambda P: inside(np.linalg.norm((P - o - (0, -0.03, -0.1)) * (1, 0.8, 0.7), axis=1) - 0.235, 0.02) * inside(P[:, 1] - o[1] - 0.08, 0.03)
    b.paint(lambda P: 0.8 * near(P) * smoothstep(0.05, 0.13, lit(P)), BLUE2, on=["skull", "snout", "jaws"]); b.paint(lambda P: 0.7 * near(P) * smoothstep(-0.12, -0.24, lit(P)), BLUE3, on=["jaws"])
    b.paint(dark, MAW2); b.paint(lambda P: dark(P) * smoothstep(-0.12, -0.05, P[:, 1] - o[1]), MAW)
    lp = lambda name, sh, col, tint=None: b.add(name, sh, col, "head", tint=tint, fuse=False, surface="skin")
    V, F = loop(L[::3] * (1.0, 1, 1) + o + (0, -0.004, 0), 0.0165, seg=12, per=4); lp("lip", (V, F), None, ramp((V[:, 2] - o[2] + 0.37) / 0.27, [(0, YELLOW), (0.6, LIP), (1, YELLOW2)]))
    sh, u = pad(put(0, 0.01, -0.2), put(0, 0.128, -0.33), 0.056, 0.02, (0, -0.75, 0.66), most=0.62, bend=(0, -0.018, 0.02)); lp("tongue", sh, None, ramp(u, [(0, MAW2), (0.25, TONGUE), (0.8, TONGUE2), (1, TONGUE2)]))
    for s in (1, -1):
        for i, (x, d, z, dz) in enumerate(((0.062, 0.166, -0.112, -0.072), (0.056, 0.136, -0.35, 0.066))):
            lp(f"fang{i}{s}", outward(tube([put(x * s, d, z + dz * 0.04), put(x * s * 0.98, d - 0.001, z + dz * 0.45), put(x * s * 0.92, d - 0.004, z + dz)], [0.0155, 0.0115, 0.0012], seg=10, per=4)), TOOTH)
    return put, lp


def horn(b, name, pts, radii, stops, bone="head"):
    V, F = outward(tube(pts, radii, seg=16, per=6)); q = spline(pts, n=40); j = ((V[:, None] - q[None]) ** 2).sum(2).argmin(1); r = np.interp(j / 39, np.linspace(0, 1, len(radii)), radii)
    b.add(name, (V, F), None, bone, tint=ramp(np.clip(((V - q[j]) / r[:, None]) @ unit(-0.1, -0.5, 0.85), -1, 1), stops), fuse=False, surface="shell")


def add_crest(b, put):
    D = [(-0.8, NAVY3), (0.0, NAVY), (0.8, NAVY2)]
    horn(b, "crest0", [put(0, 0.152, -0.055), put(0, 0.155, -0.012), put(0, 0.128, 0.07), put(0, 0.092, 0.17), put(0, 0.055, 0.262)], [0.024, 0.0275, 0.0215, 0.014, 0.0015], D)
    for s in (1, -1):
        horn(b, f"crest{s}", [put(0.004 * s, 0.158, -0.05), put(0.05 * s, 0.153, -0.022), put(0.118 * s, 0.118, 0.018), put(0.2 * s, 0.07, 0.066), put(0.285 * s, 0.02, 0.112)], [0.024, 0.0275, 0.024, 0.0165, 0.0015], D)


EAR = [(170, 160), (200, 153), (232, 146), (262, 138), (243, 153), (229, 168), (240, 187), (213, 190), (207, 212), (195, 224), (184, 208), (170, 200)]


def add_ears(b, put):
    for s in (1, -1):
        d = np.array([0.95 * s, 0.3, 0.1]); f = Vane(b, f"ear{s}", "head", put(0.105 * s, -0.035, -0.045), (170, 168), d, (0.12 * s, 0.1, 1), S * 1.12, mirror=False)
        f.shape(EAR, 0.012, (WHITE, WHITE2), per=3, smooth=False, fine=14, edge=16, bulge=0.002)
        o = put(0.09 * s, -0.02, -0.035); g = f.ex; horn(b, f"earray{s}", [o, o + g * 0.1 + UP * 0.014, o + g * 0.21 + UP * 0.03, o + g * 0.31 + UP * 0.05], [0.02, 0.0165, 0.0115, 0.0015], [(-0.8, BLUE3), (0, BLUE), (0.8, BLUE2)])
        horn(b, f"earray2{s}", [o - UP * 0.03, o + g * 0.07 - UP * 0.062, o + g * 0.125 - UP * 0.11], [0.013, 0.009, 0.0015], [(-0.8, WHITE), (0.8, WHITE2)])


def barbels(b, colour):
    for s, L in ((1, [(146, 212, -0.165), (163, 219, -0.185), (171, 238, -0.195), (170, 266, -0.2), (163, 300, -0.2), (158, 325, -0.2), (164, 337, -0.2), (175, 334, -0.2), (179, 322, -0.2)]),
                 (-1, [(76, 205, -0.03), (63, 214, -0.03), (59, 232, -0.03), (63, 258, -0.03), (71, 288, -0.03), (75, 308, -0.03), (68, 319, -0.03), (58, 313, -0.03), (56, 300, -0.03)])):
        b.add(f"barbel{s}", outward(tube([px(*q) for q in L], [0.014, 0.0135, 0.0125, 0.012, 0.0115, 0.011, 0.0105, 0.0095, 0.006], seg=10, per=5)), colour, "head", fuse=False, surface="skin")


FINS = [("seg6", (205, 98), -0.045, [(180, 106), (176, 84), (165, 62), (182, 76), (192, 66), (205, 44), (219, 20), (214, 48), (211, 74), (224, 62), (240, 46), (231, 70), (222, 88), (224, 106)]),
        ("seg5", (268, 160), -0.045, [(256, 132), (270, 124), (279, 104), (286, 126), (304, 122), (328, 112), (310, 134), (300, 150), (312, 176), (290, 172), (270, 180), (262, 176)]),
        ("tail", (378, 252), 0.125, [(356, 262), (358, 226), (356, 186), (371, 218), (380, 186), (390, 154), (393, 178), (404, 172), (397, 196), (396, 210), (414, 208), (401, 228), (395, 260)]),
        ("tail", (432, 300), 0.13, [(428, 284), (448, 279), (462, 275), (449, 289), (458, 299), (449, 303), (457, 320), (438, 314), (430, 318)])]
TAIL = [(401, 350), (384, 372), (362, 400), (343, 424), (352, 421), (357, 430), (363, 424), (369, 434), (376, 427), (384, 437), (391, 429), (398, 438), (406, 431), (414, 439), (423, 431), (433, 436), (426, 404), (418, 372), (413, 350)]


def add_fins(b):
    for i, (bone, o, away, P) in enumerate(FINS):
        f = Vane(b, f"fin{i}", bone, px(*o, away), o, E, UP, S, mirror=False)
        f.shape(P, 0.02, (WHITE, WHITE2), smooth=False, fine=14, edge=12, bulge=0.006)
    f = Vane(b, "tailfin", "tailFin", px(407, 352, 0.13), (407, 352), E, UP, S, mirror=False); f.shape(TAIL, 0.012, (WHITE, WHITE2), smooth=False, fine=15, edge=14)
    for i, (x, y) in enumerate(((342, 425), (385, 436), (434, 437))):
        a, e = px(407, 344, 0.13), px(x, y, 0.13); horn(b, f"tailray{i}", [a, a + (e - a) * 0.45 + N * 0.0, e], [0.021, 0.0145, 0.002], [(-0.8, BLUE3), (0, BLUE), (0.8, BLUE2)], "tailFin")


# the eye: a white triangle under the outer horn, u outward
GLARE = [(-1.0, -0.62), (-0.35, -0.12), (0.35, 0.42), (0.98, 0.95), (1.0, 0.2), (0.82, -0.78), (0.1, -0.88), (-0.6, -0.86)]


def gyarados(src, out, barbel=BLUE):
    k = Kit(src, coat="scales"); b = Bird(k); h = Swim(k, HC, yaw=18)
    add_body(b); put, lp = add_head(h); tree = h.skin(0.0088, 5)
    add_crest(h, put); add_ears(h, put); barbels(b, barbel); add_fins(b)
    for s in (1, -1):
        f = so.Face(tree, put(0.026 * s, 0.19, -0.055), (0.15 * s, -1, 0.45), 1); h.add(f"nose{s}", cutout(f.at, so.stroke([(-0.013 * s, 0.002), (0, 0.007), (0.014 * s, -0.001)], 0.007), 0.0025, 0.006, 0.01), INK, "head", fuse=False)
    def weigh(P, W, bi):
        t = KEY[along(P)]; q = h.back(P) - HC; W[:] = 0
        head = np.maximum(smoothstep(15.0, 15.9, t), inside(np.linalg.norm(q * (1, 1, 0.55) - (0, -0.05, -0.05), axis=1) - 0.235, 0.015) * inside(q[:, 1] - np.interp(q[:, 2], [-0.2, -0.1], [0.035, 0.09]), 0.015))
        J = [("tailFin", -9), ("tail", 1.5), ("body", 5.0), ("seg3", 8.3), ("seg4", 10.2), ("seg5", 12.0), ("seg6", 14.2), (None, 99)]; at = lambda e, w: smoothstep(e - w, e + w, t)
        for (bone, a), (_, c) in zip(J, J[1:]):
            W[:, bi[bone]] = np.maximum((1 if a < 0 else at(a, 1.0)) - (0 if c > 90 else at(c, 1.0)), 0) * (1 - head)
        W[:, bi["head"]] = head
        return W
    k.weigh = weigh; b.build(voxel=0.0088, smooth=5, band=0.005)
    V, F = ell((0, 0, 0.002), (0.128, 0.139, 0.126), sub=5); smooth = BVHTree.FromPolygons(V.tolist(), F)          # an even skin for the eyes, a hair over the skull's own
    eyes_of(Head(k, (0, 0, 0), yaw=18), smooth, (0.09, -0.102, -0.031), (0.72, -0.68, 0.12), (0.05, 0.0385), GLARE, [(None, "#EDEFF2", None), (so.oval(0.36, 0.62, (-0.06, -0.26)), "#D01238", None), (so.oval(0.13, 0.46, (-0.06, -0.26)), INK, None)], INK, brow=(0.1, 0.62), line=0.24, fine=0.014, rim=1.12, base=0.003)
    k.export(out)


if __name__ == "__main__":
    gyarados(*args())
